"""Regression coverage for the installer manifest and generated host boundaries."""
from contextlib import redirect_stderr
from copy import deepcopy
import io
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import setup_plugin
from core import adapters
from core.schema import ROOT, SPECIALISTS


class HostContractTests(unittest.TestCase):
    def test_bad_metadata_aborts_apply_before_writes(self):
        source = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        with TemporaryDirectory() as fixture:
            folder = Path(fixture)
            project = folder / "project"
            project.mkdir()
            for field, invalid in (("name", ""), ("version", 42), ("schema_version", "999"),
                                   ("supported_targets", ["unlisted"]), ("middleman", {})):
                with self.subTest(field=field):
                    manifest = deepcopy(source)
                    manifest[field] = invalid
                    (folder / "plugin.json").write_text(json.dumps(manifest), encoding="utf-8")
                    errors = io.StringIO()
                    with patch.object(adapters, "ROOT", folder), redirect_stderr(errors):
                        with self.assertRaises(SystemExit):
                            setup_plugin.main([str(project), "--target", "codex", "--apply"])
                    self.assertIn("plugin.json", errors.getvalue())
                    self.assertEqual(list(project.iterdir()), [])

    def test_host_identity_and_referenced_files(self):
        canonical = adapters.load_manifest()
        rendered = adapters.render_targets(["all", "codex-marketplace"])
        for name in (".claude-plugin", ".codex-plugin", ".antigravity-plugin", ".hawkins"):
            manifest = json.loads(rendered[Path(name) / "plugin.json"])
            for key in ("name", "version"):
                self.assertEqual(manifest[key], canonical[key])
            if name != ".hawkins":
                disk = json.loads((ROOT / name / "plugin.json").read_text(encoding="utf-8"))
                self.assertEqual(disk, manifest)
            for key in ("agents", "skills"):
                if key in manifest:
                    self.assertTrue(any(Path(manifest[key]) in path.parents for path in rendered))
        for target in ("universal", "mcp"):
            files = adapters.render_targets([target])
            installed = json.loads(files[Path(".hawkins/plugin.json")])
            self.assertEqual(installed, canonical)
            for key in ("entrypoint", "mcp_server"):
                self.assertIn(Path(".hawkins") / installed["middleman"][key], files)
            icon = installed["extensions"]["com.openai"]["interface"]["logo"]
            self.assertIn(Path(".hawkins") / icon, files)
        self.assertIn(Path("assets/hawkins-logo.png"), rendered)

    def test_generated_read_only_controls(self):
        rendered = adapters.render_targets(["codex", "claude", "opencode"])
        for role, spec in SPECIALISTS.items():
            codex = adapters.parse_codex_toml(rendered[Path(f".codex/agents/{role}.toml")])
            claude = rendered[Path(f".claude/agents/{role}.md")].split("---")[1]
            opencode = rendered[Path(f".opencode/agents/{role}.md")].split("---")[1]
            self.assertIn("  external_directory: deny", opencode)
            if spec.read_only_default:
                self.assertEqual(codex["sandbox_mode"], "read-only")
                self.assertIn("tools: Read, Grep, Glob\n", claude)
                for operation in ("edit", "write", "bash", "task"):
                    self.assertIn(f"  {operation}: deny", opencode)
            else:
                self.assertNotIn("sandbox_mode", codex)
                self.assertIn("Bash", claude)

    def test_all_targets_apply_twice_and_installed_cli_loads(self):
        with TemporaryDirectory() as folder:
            command = [sys.executable, str(ROOT / "setup_plugin.py"), folder,
                       "--target", "all", "--apply"]
            subprocess.run(command, capture_output=True, check=True)
            again = subprocess.run(command, capture_output=True, text=True, check=True)
            self.assertIn("Created 0 files", again.stdout)
            result = subprocess.run([sys.executable, ".hawkins/workflow.py", "--help"],
                                    cwd=folder, capture_output=True, text=True, check=True)
            self.assertIn("usage:", result.stdout)

    @unittest.skipUnless(os.name == "nt", "Windows junction check")
    def test_junction_blocks_all_install_writes(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            project = root / "project"
            outside = root / "outside"
            project.mkdir()
            outside.mkdir()
            subprocess.run(["cmd", "/d", "/c", "mklink", "/J", str(project / ".codex"),
                            str(outside)], capture_output=True, check=True)
            result = subprocess.run([sys.executable, str(ROOT / "setup_plugin.py"), str(project),
                                     "--target", "codex", "--apply"], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"No files written", result.stderr)
            self.assertFalse((project / "AGENTS.md").exists())
            self.assertEqual(list(outside.iterdir()), [])

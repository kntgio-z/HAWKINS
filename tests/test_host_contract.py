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
        source = json.loads((ROOT / "workflow.json").read_text(encoding="utf-8"))
        with TemporaryDirectory() as fixture:
            folder = Path(fixture)
            project = folder / "project"
            project.mkdir()
            for field, invalid in (("name", ""), ("version", 42), ("schema_version", "999"),
                                   ("supported_targets", ["unlisted"]), ("middleman", {})):
                with self.subTest(field=field):
                    manifest = deepcopy(source)
                    manifest[field] = invalid
                    (folder / "workflow.json").write_text(json.dumps(manifest), encoding="utf-8")
                    errors = io.StringIO()
                    with patch.object(adapters, "ROOT", folder), redirect_stderr(errors):
                        with self.assertRaises(SystemExit):
                            setup_plugin.main([str(project), "--target", "codex", "--apply"])
                    self.assertIn("workflow.json", errors.getvalue())
                    self.assertEqual(list(project.iterdir()), [])

    def test_host_identity_and_referenced_files(self):
        canonical = adapters.load_manifest()
        for target in ("universal", "mcp"):
            files = adapters.render_targets([target])
            installed = json.loads(files[Path(".hawkins/workflow.json")])
            self.assertEqual(installed, canonical)
            for key in ("entrypoint", "mcp_server"):
                self.assertIn(Path(".hawkins") / installed["middleman"][key], files)

    def test_project_targets_do_not_install_plugin_entrypoints(self):
        rendered = adapters.render_targets(["all"])
        for name in ("plugin.json", ".agents/plugins/marketplace.json", ".codex-plugin/plugin.json",
                     ".claude-plugin/plugin.json", ".antigravity-plugin/plugin.json"):
            with self.subTest(name=name):
                self.assertNotIn(Path(name), rendered)

    def test_plugin_catalogs_discover_all_role_skills(self):
        expected = {"hawkins"}
        catalog = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
        bundle = ROOT / catalog["plugins"][0]["source"]["path"]
        for host in ("codex", "claude"):
            manifest = json.loads((bundle / f".{host}-plugin/plugin.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["name"], "hawkins")
            skill_root = bundle / manifest["skills"]
            skills = list(skill_root.glob("*/SKILL.md"))
            self.assertEqual({path.parent.name for path in skills}, expected)
            for path in skills:
                body = path.read_text(encoding="utf-8")
                self.assertIn(f"name: {path.parent.name}\n", body)
                self.assertIn("description:", body)
        catalog = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
        entry = catalog["plugins"][0]
        self.assertEqual(catalog["name"], "hawkins")
        self.assertEqual(entry["name"], "hawkins")
        self.assertEqual(entry["source"], {"source": "local", "path": "./plugins/hawkins"})
        self.assertTrue((ROOT / entry["source"]["path"] / ".codex-plugin/plugin.json").is_file())
        claude = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(claude["plugins"][0]["source"], "./plugins/hawkins")
        self.assertEqual(claude["plugins"][0]["name"], "hawkins")

    def test_generated_read_only_controls(self):
        rendered = adapters.render_targets(["codex", "claude", "opencode"])
        for role, spec in SPECIALISTS.items():
            codex = adapters.parse_codex_toml(rendered[Path(f".codex/agents/{role}.toml")])
            claude = rendered[Path(f".claude/agents/{role}.md")].split("---")[1]
            opencode = rendered[Path(f".opencode/agents/{role}.md")].split("---")[1]
            self.assertIn("  external_directory: deny", opencode)
            self.assertIn("  task: deny\n", opencode)
            if spec.read_only_default:
                self.assertEqual(codex["sandbox_mode"], "read-only")
                self.assertIn("tools: Read, Grep, Glob\n", claude)
                for operation in ("edit", "write", "bash", "task"):
                    self.assertIn(f"  {operation}: deny", opencode)
            else:
                self.assertNotIn("sandbox_mode", codex)
                self.assertIn("Bash", claude)

    def test_bootstrap_supplies_roles_and_preserves_guide_across_init(self):
        for target, guide in (("codex", "AGENTS.md"), ("opencode", "AGENTS.md"),
                              ("claude", "CLAUDE.md"), ("gemini", "GEMINI.md"),
                              ("copilot", ".github/copilot-instructions.md"),
                              ("antigravity", ".agents/rules/AGENTS.md")):
            with self.subTest(target=target):
                files = adapters.render_bootstrap_skills([target])
                reference = Path(adapters.SKILL_ROOTS[target]) / "hawkins/reference/AGENTS.md"
                self.assertEqual(files[reference], (ROOT / "AGENTS.md").read_text(encoding="utf-8"))
                self.assertEqual(files[Path(guide)], adapters.render_targets([target])[Path(guide)])
                self.assertFalse(any("agents" in path.parts for path in files))

    def test_antigravity_profile_descriptions_are_quoted_scalars(self):
        files = adapters.render_targets(["antigravity"])
        for role in ("hopper", *SPECIALISTS):
            with self.subTest(role=role):
                profile = files[Path(f".agents/agents/{role}.md")]
                self.assertEqual("subagent: true" in profile.split("---")[1], role != "hopper")
                description = profile.split("\ndescription: ", 1)[1].splitlines()[0]
                self.assertIsInstance(json.loads(description), str)

    def test_init_adds_main_session_coordinator_for_each_skill_target(self):
        for target, root in adapters.SKILL_ROOTS.items():
            with self.subTest(target=target):
                path = Path(root) / "hopper/SKILL.md"
                self.assertNotIn(path, adapters.render_bootstrap_skills([target]))
                coordinator = adapters.render_targets([target], include_skills=True)[path]
                self.assertIn("name: hopper\n", coordinator)
                self.assertIn("lead and integrator in the main session", coordinator)
                self.assertNotIn("Do not spawn agents", coordinator)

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
    def test_junction_blocks_initialized_install_writes(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            project = root / "project"
            outside = root / "outside"
            project.mkdir()
            outside.mkdir()
            mklink = subprocess.run(
                ["cmd", "/d", "/c", "mklink", "/J", str(project / ".codex"), str(outside)],
                capture_output=True,
                text=True,
            )
            if mklink.returncode != 0:
                if "Access is denied" in mklink.stderr:
                    self.skipTest("Junctions unavailable")
                mklink.check_returncode()
            result = subprocess.run([sys.executable, str(ROOT / "setup_plugin.py"), str(project),
                                     "--target", "codex", "--init", "--yes", "--apply"], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"No files written", result.stderr)
            self.assertFalse((project / "AGENTS.md").exists())
            self.assertEqual(list(outside.iterdir()), [])

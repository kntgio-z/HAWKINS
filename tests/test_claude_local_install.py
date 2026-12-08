"""Opt-in vendor CLI check with a disposable project and configuration directory."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


class ClaudeLocalInstallTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("HAWKINS_TEST_CLAUDE") == "1", "opt-in Claude CLI check")
    def test_local_marketplace_install(self):
        root = Path(__file__).resolve().parents[1]
        cli = shutil.which("claude.cmd" if os.name == "nt" else "claude")
        self.assertIsNotNone(cli)
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            project.mkdir()
            env = {**os.environ, "CLAUDE_CONFIG_DIR": str(Path(tmp) / "config"),
                   "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"}

            def run(*args):
                result = subprocess.run([cli, "plugin", *args], env=env, cwd=project,
                                        capture_output=True, text=True, timeout=60)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                return result.stdout

            run("marketplace", "add", str(root), "--scope", "local")
            run("install", "hawkins@hawkins", "--scope", "local")
            registered = json.loads(run("list", "--json"))
            installed, = [p for p in registered if p["id"] == "hawkins@hawkins"]
            self.assertTrue(installed["enabled"])
            package = Path(installed["installPath"])
            self.assertTrue(package.is_relative_to(Path(tmp)))
            self.assertEqual(list(package.rglob("SKILL.md")), [package / "skills/hawkins/SKILL.md"])
            self.assertFalse((package / "agents").exists())

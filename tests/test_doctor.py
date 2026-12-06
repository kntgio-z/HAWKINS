import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import setup_plugin


class DoctorTests(unittest.TestCase):
    def test_doctor_reads_git_state_without_writing_or_printing_paths(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            env = dict(os.environ, HOME=tmp, USERPROFILE=tmp, HAWKINS_SKILLS_DIR=tmp)
            def run(*args):
                return subprocess.run([sys.executable, "-B", str(setup_plugin.ROOT / "setup_plugin.py"),
                                       tmp, "--doctor", *args], capture_output=True, text=True, env=env)
            self.assertIn("Git: unavailable", run().stdout)
            self.assertFalse(list(root.iterdir()))
            self.assertNotEqual(run("--apply").returncode, 0)
            self.assertFalse(list(root.iterdir()))
            subprocess.run(["git", "init", "-q", tmp], check=True, env=env)
            self.assertIn("working tree clean", run().stdout)
            (root / "private-fixture").touch()
            before = {p: p.stat().st_mtime_ns for p in root.rglob("*")}
            result = run()
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("working tree has changes", result.stdout)
            self.assertIn("ponytail unavailable", result.stdout)
            self.assertNotIn("private-fixture", result.stdout)
            self.assertEqual(before, {p: p.stat().st_mtime_ns for p in root.rglob("*")})

    def test_reads_matching_host_metadata_and_distinguishes_git_failure(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = root / "node_modules/@openai/codex/package.json"
            manifest.parent.mkdir(parents=True)
            manifest.write_text('{"name":"@openai/codex","version":"1.2.3"}')
            with patch("setup_plugin.shutil.which", return_value=str(root / "codex")):
                self.assertIn("1.2.3 detected", setup_plugin.host_version("codex"))
                manifest.write_text("{}")
                self.assertIn("unavailable", setup_plugin.host_version("codex"))
            with patch("setup_plugin.subprocess.run", side_effect=subprocess.TimeoutExpired("git", 10)):
                self.assertTrue(setup_plugin.repository_health(root)[1])

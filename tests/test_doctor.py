import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import setup_plugin


class DoctorTests(unittest.TestCase):
    def test_global_doctor_checks_real_files_and_only_selected_hosts(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            def run(*args):
                return subprocess.run(
                    [sys.executable, "-B", str(setup_plugin.ROOT / "hawkins_cli.py"),
                     "--global", *args], cwd=home, text=True, capture_output=True,
                    env=dict(os.environ, HOME=tmp, USERPROFILE=tmp), timeout=30,
                )

            missing = run("--doctor")
            self.assertEqual(missing.returncode, 1, missing.stderr)
            self.assertEqual(missing.stdout.count("missing"), 8)
            self.assertEqual(list(home.iterdir()), [])
            install = run("--target", "claude", "--apply")
            self.assertEqual(install.returncode, 0, install.stderr)
            healthy = run("--doctor", "--target", "claude")
            self.assertEqual(healthy.returncode, 0, healthy.stderr)
            self.assertEqual(healthy.stdout.count("current"), 4)
            self.assertIn("reference/companion-review.md", healthy.stdout.replace("\\", "/"))
            skill = home / ".claude/skills/hawkins/SKILL.md"
            skill.write_bytes(b"private custom instructions")
            stamp = skill.stat().st_mtime_ns
            result = run("--doctor", "--target", "claude")
            self.assertEqual(result.returncode, 1)
            self.assertIn("modified", result.stdout)
            self.assertIn("SKILL.md", result.stdout)
            self.assertNotIn("private custom instructions", result.stdout + result.stderr)
            self.assertEqual(skill.stat().st_mtime_ns, stamp)
            (home / ".agents").write_bytes(b"keep")
            blocked = run("--doctor", "--target", "codex")
            self.assertEqual(blocked.returncode, 1)
            self.assertEqual(blocked.stdout.count("blocked"), 4)
            self.assertEqual((home / ".agents").read_bytes(), b"keep")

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

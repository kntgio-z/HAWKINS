"""User-level installs exercise the real CLI against a disposable home."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


class GlobalInstallTests(unittest.TestCase):
    def test_upgrade_previews_backs_up_and_preserves_modified_files(self):
        with TemporaryDirectory() as folder:
            home = Path(folder)
            targets = ("--target", "codex,claude")
            installed = self.run_install(home, *targets, "--output-mode", "neutral", "--apply")
            self.assertEqual(installed.returncode, 0, installed.stderr)
            rel = Path(".agents/skills/hawkins/SKILL.md")
            old = (home / rel).read_bytes()
            doctor = self.run_install(home, *targets, "--doctor")
            self.assertEqual(doctor.returncode, 0, doctor.stderr)
            self.assertIn("current (different output mode)", doctor.stdout)
            preview = self.run_install(home, *targets, "--upgrade")
            self.assertEqual(preview.returncode, 0, preview.stderr)
            self.assertEqual((home / rel).read_bytes(), old)
            self.assertFalse(list(home.glob("hawkins-backup-*")))

            edited = home / ".claude/skills/hawkins/reference/setup.md"
            original = edited.read_bytes()
            edited.write_bytes(original + b"local change")
            refused = self.run_install(home, *targets, "--upgrade", "--apply")
            self.assertEqual(refused.returncode, 2, refused.stderr)
            self.assertEqual(edited.read_bytes(), original + b"local change")
            self.assertEqual((home / rel).read_bytes(), old)
            self.assertFalse(list(home.glob("hawkins-backup-*")))

            edited.write_bytes(original)
            upgraded = self.run_install(home, *targets, "--upgrade", "--apply")
            self.assertEqual(upgraded.returncode, 0, upgraded.stderr)
            backup, = home.glob("hawkins-backup-*")
            self.assertEqual((backup / rel).read_bytes(), old)
            self.assertNotEqual((home / rel).read_bytes(), old)
            repeat = self.run_install(home, *targets, "--upgrade", "--apply")
            self.assertEqual(repeat.returncode, 0, repeat.stderr)
            self.assertIn("Created 0 files", repeat.stdout)
            self.assertEqual(list(home.glob("hawkins-backup-*")), [backup])

    def run_install(self, home, *args, entry="setup_plugin.py"):
        return subprocess.run(
            [sys.executable, str(ROOT / entry), "--global", *args],
            cwd=home, env={**os.environ, "HOME": str(home), "USERPROFILE": str(home)},
            text=True, capture_output=True, timeout=30,
        )

    def test_preview_apply_and_repeat_install(self):
        with TemporaryDirectory() as folder:
            home = Path(folder)
            preview = self.run_install(home, "--target", "codex,claude", entry="hawkins_cli.py")
            self.assertEqual(preview.returncode, 0, preview.stderr)
            self.assertEqual(list(home.iterdir()), [])
            for _ in range(2):
                result = self.run_install(home, "--target", "codex,claude", "--apply", entry="hawkins_cli.py")
                self.assertEqual(result.returncode, 0, result.stderr)
            expected = {
                f"{host}/skills/hawkins/{file}"
                for host in (".agents", ".claude")
                for file in ("SKILL.md", "reference/setup.md", "reference/AGENTS.md", "reference/companion-review.md")
            }
            self.assertEqual({p.relative_to(home).as_posix() for p in home.rglob("*") if p.is_file()}, expected)
            guide = (home / ".agents/skills/hawkins/reference/AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("## Specialists", guide)
            for host in (".agents", ".claude"):
                skill = (home / host / "skills/hawkins/SKILL.md").read_text(encoding="utf-8")
                for shorthand in ("$hawkins:<agent>", "/hawkins:<agent>", "$hawkins init", "/hawkins init"):
                    self.assertIn(shorthand, skill)

    def test_conflict_blocks_all_writes(self):
        with TemporaryDirectory() as folder:
            home = Path(folder)
            existing = home / ".claude/skills/hawkins/SKILL.md"
            existing.parent.mkdir(parents=True)
            existing.write_text("custom instructions", encoding="utf-8")
            result = self.run_install(home, "--target", "codex,claude", "--apply")
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(existing.read_text(encoding="utf-8"), "custom instructions")
            self.assertFalse((home / ".agents").exists())

    def test_project_and_unsupported_options_are_rejected(self):
        invalid = [[], ["--target", "all"], ["--target", "cursor"],
                   [".", "--target", "codex"], ["--target", "codex", "--init"],
                   ["--target", "codex", "--roles-only"], ["--target", "codex", "--doctor"]]
        with TemporaryDirectory() as folder:
            home = Path(folder)
            for args in invalid:
                with self.subTest(args=args):
                    result = self.run_install(home, *args, "--apply")
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(list(home.iterdir()), [])

    def test_redirected_skill_root_is_rejected(self):
        with TemporaryDirectory() as folder, TemporaryDirectory() as outside:
            home = Path(folder)
            try:
                (home / ".agents").symlink_to(outside, target_is_directory=True)
            except OSError:
                self.skipTest("Host does not permit symlink creation")
            result = self.run_install(home, "--target", "codex", "--apply")
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(list(Path(outside).iterdir()), [])


if __name__ == "__main__":
    unittest.main()

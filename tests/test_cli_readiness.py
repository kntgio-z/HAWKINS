"""CLI preview safety and published help examples."""
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


CLI = Path(__file__).resolve().parents[1] / "hawkins_cli.py"


class CLIReadinessTests(unittest.TestCase):
    def test_conflicting_preview_and_apply_never_write(self):
        for flags in (("--dry-run", "--apply"), ("--apply", "--dry-run"),
                      ("--dry-run", "--app"), ("--dry-run", "--appl")):
            with self.subTest(flags=flags), TemporaryDirectory() as folder:
                result = subprocess.run(
                    [sys.executable, "-B", str(CLI), "init", folder,
                     "--target", "codex", "--yes", *flags],
                    capture_output=True, text=True, timeout=20,
                )
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn(flags[-1], result.stderr)
                self.assertEqual(list(Path(folder).iterdir()), [])

    def test_advertised_translation_formats_work(self):
        help_result = subprocess.run(
            [sys.executable, "-B", str(CLI), "--help"],
            capture_output=True, text=True, check=True, timeout=20,
        )
        formats = help_result.stdout.split("[--format ", 1)[1].split("]", 1)[0].split("|")
        for output_format in formats:
            with self.subTest(output_format=output_format):
                result = subprocess.run(
                    [sys.executable, "-B", str(CLI), "translate", "fix typo", "--format", output_format],
                    capture_output=True, text=True, timeout=20,
                )
                self.assertEqual(result.returncode, 0, result.stderr)

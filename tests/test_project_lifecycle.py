"""Exercise each project adapter through the packaged CLI, in a fresh checkout."""
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from core.adapters import SKILL_ROOTS, SUPPORTED_TARGETS


class ProjectLifecycleTests(unittest.TestCase):
    def test_bootstrap_init_and_repeat_per_target(self):
        cli = Path(__file__).resolve().parents[1] / "plugins/hawkins/skills/hawkins/runtime/hawkins_cli.py"
        for host in SUPPORTED_TARGETS:
            with self.subTest(host=host), TemporaryDirectory() as tmp:
                project = Path(tmp)
                def run(*args):
                    p = subprocess.run([sys.executable, "-B", str(cli), *args, "--target", host],
                                       cwd=tmp, capture_output=True, text=True, timeout=60)
                    self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
                    return p.stdout

                run("--dry-run")
                self.assertEqual(list(project.iterdir()), [])
                run("--apply")
                skills = SKILL_ROOTS.get(host)
                if skills:
                    self.assertEqual([p.parent.name for p in (project / skills).rglob("SKILL.md")], ["hawkins"])
                self.assertFalse((project / ".hawkins.md").exists())
                run("init", "--yes")
                self.assertTrue((project / ".hawkins.md").is_file())
                if skills:
                    self.assertTrue((project / skills / "nancy/SKILL.md").is_file())
                self.assertIn("Created 0 files", run("init", "--yes"))

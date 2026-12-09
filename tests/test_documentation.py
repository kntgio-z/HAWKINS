"""Run the published workflow example as a reader would in a fresh project."""
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from core.translator import translate_prompt
from mcp_server import resolve_protocol


ROOT = Path(__file__).resolve().parents[1]


class DocumentationTests(unittest.TestCase):
    def test_routine_documentation_example_without_recorder(self):
        section = (ROOT / "docs" / "usage.md").read_text(encoding="utf-8").split(
            "## Routine work", 1)[1].split("## Resuming a task", 1)[0]
        command = re.search(r"```sh\n(.+?)\n```", section, re.S)[1]
        args = shlex.split(command)
        self.assertEqual(args[0], "python")
        with TemporaryDirectory() as folder:
            project = Path(folder)
            (project / "README.md").write_text("[Setup](SETUP.md)\n", encoding="utf-8")
            (project / "SETUP.md").write_text("Setup instructions\n", encoding="utf-8")
            result = subprocess.run([sys.executable, *args[1:]], cwd=project,
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, (result.stdout, result.stderr))
            self.assertFalse((project / ".hawkins-workflow.sqlite3").exists())
            (project / "SETUP.md").unlink()
            result = subprocess.run([sys.executable, *args[1:]], cwd=project,
                                    capture_output=True, text=True, timeout=30)
            self.assertNotEqual(result.returncode, 0)

    def test_routing_examples(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        section = readme.split("### Routing examples", 1)[1].split("## Roles", 1)[0]
        rows = re.findall(r"^\| (.+?) \| `(\w+)` \| (.+?) \|$", section, re.M)
        self.assertTrue(rows)
        for prompt, alias, crew in rows:
            with self.subTest(prompt=prompt):
                result = translate_prompt(prompt)
                self.assertEqual(result.protocol_id, resolve_protocol(alias))
                self.assertEqual([role.role_id for role in result.assignments], crew.split(", "))

    def test_usage_walkthrough_and_evidence(self):
        section = (ROOT / "docs" / "usage.md").read_text(encoding="utf-8").split(
            "## Resuming a task and recording evidence", 1
        )[1]
        commands = re.search(r"```sh\n(.+?)\n```", section, re.S)[1].splitlines()
        published = json.loads(re.search(r"```json\n(.+?)\n```", section, re.S)[1])
        with TemporaryDirectory() as folder:
            project = Path(folder)
            subprocess.run([sys.executable, str(ROOT / "setup_plugin.py"), folder,
                            "--target", "universal", "--apply"], check=True, capture_output=True)
            (project / "result.txt").write_bytes(b"42")
            env = dict(os.environ, HAWKINS_SKILLS_DIR=folder, HOME=folder, USERPROFILE=folder)
            for line in commands:
                args = shlex.split(line)
                self.assertEqual(args[0], "python")
                result = subprocess.run([sys.executable, *args[1:]], cwd=project, env=env,
                                        capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, (line, result.stdout, result.stderr))
            status = json.loads(result.stdout)
            self.assertEqual(status["phase"], "Complete")
            self.assertIn(published, status["evidence"])

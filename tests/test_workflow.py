"""Drive the shipped local CLI against disposable projects and synthetic data."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
LEDGER = "Skipped / Not Checked / Known Risks"


class WorkflowCLITests(unittest.TestCase):
    def setUp(self):
        fixture = TemporaryDirectory()
        self.addCleanup(fixture.cleanup)
        self.project = Path(fixture.name)
        self.script = ROOT / "workflow.py"
        self.env = dict(os.environ)
        self.env.update(HOME=fixture.name, USERPROFILE=fixture.name, HAWKINS_SKILLS_DIR=fixture.name)
        self.env.pop("CODEX_HOME", None)
        self.env.pop("PYTHONPATH", None)
        self.source = self.project / "tokens.py"
        self.source.write_text("enabled = True\n")

    def cli(self, *args, code=0):
        run = subprocess.run([sys.executable, str(self.script), "task", *args], cwd=self.project,
                             capture_output=True, text=True, env=self.env, timeout=20)
        self.assertEqual(run.returncode, code, (run.stdout, run.stderr))
        return json.loads(run.stdout)

    def begin(self):
        self.cli("start", "--goal", "Verify file-backed settings")
        self.cli("advance", "Discover", "Validate configuration")
        self.cli("advance", "Plan", "Exercise file access", "--boundary", "filesystem")
        self.cli("advance", "Execute", "Prepared settings")

    def check_file(self):
        return self.cli("check", "--file", "tokens.py", "--boundary", "filesystem", "--",
                        sys.executable, "-c", "from pathlib import Path; assert Path('tokens.py').is_file()")

    def test_installed_cli_handoff_resume_and_post_handoff_staleness(self):
        install = subprocess.run([sys.executable, str(ROOT / "setup_plugin.py"), str(self.project),
                                  "--target", "universal", "--apply"], capture_output=True, text=True,
                                 cwd=self.project, env=self.env, timeout=20)
        self.assertEqual(install.returncode, 0, (install.stdout, install.stderr))
        self.script = self.project / ".hawkins" / "workflow.py"
        self.begin()
        state = self.cli("advance", "Verify", "unproven", code=1)
        self.assertEqual(state["phase"], "Verify")
        self.assertEqual(self.cli("status", code=1)["blocked"], state["blocked"])
        self.cli("retry", "Verified no check ran")
        self.check_file()
        self.cli("advance", "Verify", "File command succeeded")
        self.cli("advance", "Review", "Inspected evidence", "--gap", "Windows ACLs unchecked")
        self.cli("advance", "Handoff", "Delivered configuration")
        state = self.cli("status")
        self.assertEqual(state["phase"], "Complete")
        self.assertIn("Windows ACLs unchecked", state[LEDGER])
        self.assertTrue(state["failures"])
        self.source.write_text("enabled = False\n")
        state = self.cli("status", code=1)
        self.assertEqual(state["phase"], "Verify")
        self.assertIn("stale", state["blocked"]["reason"])
        self.cli("retry", "Inspected settings edit")
        state = self.check_file()
        self.assertEqual(len(state["evidence"]), 1)
        self.cli("advance", "Verify", "Rechecked edited settings")

    def test_hook_failure_cannot_be_skipped_and_retry_preserves_history(self):
        self.cli("start", "--goal", "Inspect documentation")
        self.cli("advance", "Discover", "Read docs")
        self.cli("advance", "Plan", "Check text", "--no-boundary", "Copy-only edit")
        state = self.cli("fail", "hook", "Formatter failed", code=1)
        self.assertIn("Copy-only edit", str(state[LEDGER]))
        self.assertFalse(state["blocked"]["automatic_retry"])
        self.assertEqual(state["blocked"]["step"], "Execute")
        state = self.cli("status", code=1)
        self.assertEqual(state["blocked"]["reason"], "Formatter failed")
        self.cli("retry", "Repaired formatter configuration")
        state = self.cli("advance", "Execute", "Completed formatting")
        self.assertIsNone(state["blocked"])
        self.assertEqual(state["failures"][0]["reason"], "Formatter failed")
        self.assertIn("configuration", state["failures"][0]["reconciliation"])

    def test_interruption_after_command_effect_before_recording_result(self):
        self.begin()
        # Exit the actual CLI process at the precise crash window after its
        # subprocess returns. No sleeps, process signals or timing assumptions.
        runner = self.project / "interrupt.py"
        runner.write_text(
            "import os, sys\n"
            f"sys.path.insert(0, {str(ROOT)!r})\n"
            "import workflow\n"
            "run_check = workflow.run_check\n"
            "def interrupted(*args, **kwargs):\n"
            "    run_check(*args, **kwargs)\n"
            "    os._exit(72)\n"
            "workflow.run_check = interrupted\n"
            "sys.exit(workflow.main())\n"
        )
        effect = self.project / "effects.txt"
        command = "with open('effects.txt', 'a') as stream: stream.write('performed\\n')"
        run = subprocess.run([sys.executable, str(runner), "task", "check", "--file",
                              "tokens.py", "--boundary", "filesystem", "--", sys.executable,
                              "-c", command], cwd=self.project, env=self.env, timeout=20)
        self.assertEqual(run.returncode, 72)
        self.assertEqual(effect.read_text().splitlines(), ["performed"])
        state = self.cli("status", code=1)
        self.assertEqual(state["phase"], "Verify")
        self.assertEqual(state["blocked"]["kind"], "interrupted")
        self.assertEqual(state["evidence"], [])
        self.cli("retry", "Confirmed the command wrote effects.txt once")
        self.check_file()
        self.cli("advance", "Verify", "Checked current workspace")
        self.assertEqual(effect.read_text().splitlines(), ["performed"])

    def test_different_argv_retry_preserves_failed_check(self):
        self.begin()
        bad = "raise SystemExit(7)"
        self.cli("check", "--file", "tokens.py", "--boundary", "filesystem", "--",
                 sys.executable, "-c", bad, code=1)
        self.cli("retry", "Corrected the verification command")
        state = self.check_file()
        self.assertEqual(len(state["previous_evidence"]), 1)
        self.assertEqual(state["previous_evidence"][0]["exit_code"], 7)
        self.assertEqual(state["previous_evidence"][0]["command"][-1], bad)
        self.assertEqual(len(state["evidence"]), 1)
        self.assertEqual(state["evidence"][0]["exit_code"], 0)
        self.cli("advance", "Verify", "Corrected check passed")

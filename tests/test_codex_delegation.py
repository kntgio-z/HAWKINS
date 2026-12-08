"""Opt-in authenticated host test. Normal host trust checks remain active."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


class CodexDelegationTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("HAWKINS_TEST_CODEX") == "1", "opt-in signed-in Codex check")
    def test_coordinator_receives_child_result(self):
        cli = Path(__file__).resolve().parents[1] / "hawkins_cli.py"
        for entry in ("hawkins", "hopper"):
            with self.subTest(entry=entry), TemporaryDirectory() as tmp:
                subprocess.run(["git", "init", "-q", tmp], check=True)
                subprocess.run([sys.executable, "-B", str(cli), "init", tmp, "--target",
                                "codex", "--yes"], check=True, capture_output=True)
                result = subprocess.run(
                    ["codex", "exec", "--ephemeral", "-C", tmp, "-s", "read-only", "--json",
                     f"${entry} Delegate a read-only check to the nancy specialist. "
                     "Have the child report the purpose in .hawkins.md. Return its result."],
                    stdin=subprocess.DEVNULL, capture_output=True, text=True,
                    encoding="utf-8", errors="replace", timeout=300,
                )
                self.assertEqual(result.returncode, 0, result.stderr[-1500:])
                spawned = set()
                completed = set()
                for line in result.stdout.splitlines():
                    event = json.loads(line)
                    item = event.get("item", {})
                    if event.get("type") != "item.completed" or item.get("type") != "collab_tool_call":
                        continue
                    if item.get("tool") == "spawn_agent":
                        spawned.update(item.get("receiver_thread_ids", []))
                    if item.get("tool") == "wait":
                        completed.update(child for child, state in item.get("agents_states", {}).items()
                                         if state.get("status") == "completed" and state.get("message"))
                self.assertTrue(spawned & completed, f"{entry} returned without a completed child handoff")

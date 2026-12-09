"""Installed MCP setup and recovery from malformed requests."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from core.redaction import sanitize


ROOT = Path(__file__).resolve().parents[1]


class MCPReadinessTests(unittest.TestCase):
    def run_server(self, server, messages, cwd):
        result = subprocess.run(
            [sys.executable, "-B", str(server)], cwd=cwd,
            input="\n".join(json.dumps(message) for message in messages) + "\n",
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return [json.loads(line) for line in result.stdout.splitlines()]

    def test_installed_mcp_setup_supplies_playbook_without_writing_context(self):
        with TemporaryDirectory() as folder, patch.dict("os.environ", {
            "HAWKINS_REDACT_ENV": "MCP_REFERENCE_SECRET", "MCP_REFERENCE_SECRET": "project",
        }):
            project = Path(folder)
            install = subprocess.run(
                [sys.executable, "-B", str(ROOT / "setup_plugin.py"), folder,
                 "--target", "mcp", "--apply"], capture_output=True, text=True,
            )
            self.assertEqual(install.returncode, 0, install.stderr)
            before = {path.relative_to(project): path.read_bytes()
                      for path in project.rglob("*") if path.is_file()}
            messages = [
                {"jsonrpc": "2.0", "id": index, "method": "tools/call",
                 "params": {"name": "translate_prompt", "arguments":
                            {"prompt": "/hawkins init", "format": fmt}}}
                for index, fmt in enumerate(("json", "markdown"), 1)
            ]
            replies = self.run_server(project / ".hawkins/mcp_server.py", messages, project)
            canonical = (ROOT / "skills/hawkins/reference/setup.md").read_text(encoding="utf-8")
            for reply in replies:
                self.assertFalse(reply["result"]["isError"])
                texts = [block["text"] for block in reply["result"]["content"]]
                self.assertIn(sanitize(canonical), texts)
                self.assertTrue(all("project" not in text for text in texts))
            self.assertEqual((project / ".hawkins/reference/setup.md").read_text(encoding="utf-8"), canonical)
            after = {path.relative_to(project): path.read_bytes()
                     for path in project.rglob("*") if path.is_file()}
            self.assertEqual(before, after)

    def test_invalid_requests_do_not_stop_later_ping(self):
        invalid = [[], None, 1, "request", {},
                   {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": [1]},
                   {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": "bad"}]
        messages = [*invalid, {"jsonrpc": "2.0", "id": 99, "method": "ping"}]
        replies = self.run_server(ROOT / "mcp_server.py", messages, ROOT)
        self.assertEqual(len(replies), len(messages))
        for reply in replies[:-1]:
            self.assertIn(reply["error"]["code"], (-32600, -32602))
        self.assertEqual(replies[-1], {"jsonrpc": "2.0", "id": 99, "result": {}})

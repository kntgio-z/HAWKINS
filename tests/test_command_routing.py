"""Explicit chat commands take precedence over task keywords."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from core.translator import translate_prompt
import mcp_server


ROOT = Path(__file__).resolve().parents[1]


class CommandRoutingTests(unittest.TestCase):
    def test_lead_selection_keeps_specialist_routing(self):
        for task in ("plan CSV export", "debug stale results in search"):
            regular = translate_prompt("/hawkins " + task)
            lead = translate_prompt("/hawkins:hopper " + task)
            self.assertEqual([r.role_id for r in lead.assignments],
                             [r.role_id for r in regular.assignments])
        self.assertEqual(translate_prompt("/hawkins:hopper").assignments[0].role_id, "hopper")

    def test_read_only_commands_override_payload_routing(self):
        for prefix in ("$hawkins", "/hawkins", "/HAWKINS:HAWKINS"):
            for command, category, first_role in (
                ("plan", "requirements_planning", "mike"),
                ("spec", "requirements_planning", "mike"),
                ("doctor", "diagnostics", "steve"),
                ("list agents", "list_agents", "hopper"),
            ):
                for task in ("", " CSV export", " build end-to-end backend API UI auth tests", " production outage"):
                    with self.subTest(prefix=prefix, command=command, task=task):
                        result = translate_prompt(f"{prefix} {command}{task}")
                        self.assertEqual(result.request_category, category)
                        self.assertEqual(result.execution_posture, "read-only")
                        self.assertEqual(result.assignments[0].role_id, first_role)
                        self.assertTrue(all(role.read_only for role in result.assignments))
                        if command in ("doctor", "list agents"):
                            self.assertEqual(len(result.assignments), 1)
                            self.assertFalse(result.requires_handoffs)

    def test_command_boundaries_and_specialist_selection(self):
        for prompt in ("/hawkins plan-db", "/hawkins doctoring", "/hawkins list agents_extra"):
            with self.subTest(prompt=prompt):
                self.assertNotIn(translate_prompt(prompt).request_category,
                                 ("requirements_planning", "diagnostics", "list_agents"))
        result = translate_prompt("/hawkins:dustin plan CSV export")
        self.assertEqual([role.role_id for role in result.assignments], ["dustin"])
        self.assertEqual(translate_prompt("/hawkins init").request_category, "project_setup")

    def test_cli_and_mcp_share_command_routing(self):
        process = subprocess.run(
            [sys.executable, str(ROOT / "hawkins_cli.py"), "translate",
             "/hawkins plan CSV export", "--format", "json"],
            capture_output=True, text=True, check=True,
        )
        self.assertEqual(json.loads(process.stdout)["execution_posture"], "read-only")
        response = mcp_server.handle_request({
            "jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": "translate_prompt", "arguments": {"prompt": "$hawkins list agents"}},
        })
        self.assertFalse(response["result"]["isError"])
        payload = json.loads(response["result"]["content"][0]["text"])
        self.assertEqual(payload["request_category"], "list_agents")
        self.assertEqual([role["role_id"] for role in payload["assignments"]], ["hopper"])

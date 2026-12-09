import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import mcp_server
from core.redaction import MASK, RedactionError, sanitize

ROOT = Path(__file__).resolve().parents[1]


class RedactionTests(unittest.TestCase):
    def test_recursive_evidence_and_handoff(self):
        with patch.dict(os.environ, {"HAWKINS_REDACT_ENV": "FIXTURE_VALUE", "FIXTURE_VALUE": "opaque-fixture"}):
            data = {
                "argv": ["check", "--api-key", "flag-fixture"],
                "output": "request failed: Authorization: Bearer header-fixture",
                "ledger": [{"password": "nested-fixture"}, "retry opaque-fixture", "API_KEY='quoted fixture'"],
                "artifact": "logs/sk-example0123456789",
                "code": 9,
            }
            result = sanitize(data)
        serialized = json.dumps(result)
        for secret in ("flag-fixture", "header-fixture", "nested-fixture", "opaque-fixture", "quoted fixture", "sk-example0123456789"):
            self.assertNotIn(secret, serialized)
        self.assertEqual(result["code"], 9)
        self.assertIn("request failed", result["output"])
        self.assertIn(MASK, serialized)

    def test_repeated_sanitization_and_quoted_diagnostics(self):
        line = 'Authorization: Bearer header-fixture; {"api_key": "quoted value"}'
        expected = 'Authorization: Bearer [REDACTED]; {"api_key": "[REDACTED]"}'
        self.assertEqual(sanitize(line), expected)
        self.assertEqual(sanitize(expected), expected)
        self.assertEqual(sanitize('token="interrupted value'), 'token="[REDACTED]"')

    def test_unsafe_shape_fails_closed(self):
        with self.assertRaisesRegex(RedactionError, "^Redaction failed. Diagnostic output withheld.$"):
            sanitize({"detail": {"synthetic-private-data"}})

    def test_mcp_redacts_nested_json_and_error(self):
        for tool, args in (
            ("translate_prompt", {"prompt": "fix issue with API_KEY=sample-sensitive-value"}),
            ("get_specialist_profile", {"role": "API_KEY=sample-sensitive-value"}),
        ):
            reply = mcp_server.handle_request({
                "jsonrpc": "2.0", "id": 7, "method": "tools/call",
                "params": {"name": tool, "arguments": args},
            })
            body = reply["result"]["content"][0]["text"]
            self.assertNotIn("sample-sensitive-value", body)
            self.assertIn(MASK, body)
            self.assertEqual(reply["id"], 7)
            if tool == "translate_prompt":
                self.assertIn(MASK, json.loads(body)["original_prompt"])

    def test_cli_diagnostics_across_process_boundary(self):
        secret = "opaque-cli-fixture"
        env = dict(os.environ, HAWKINS_REDACT_ENV="EXTRA_FIXTURE", EXTRA_FIXTURE=secret)
        for args, expected in (
            (["-m", "core.translator", "--de-theme", "trace " + secret], 0),
            (["setup_plugin.py", "--target", secret, "."], 2),
            (["setup_hawkins.py", str(ROOT / secret / "absent")], 1),
            (["hawkins_cli.py", str(ROOT / secret / "absent")], 1),
        ):
            process = subprocess.run([sys.executable, *args], cwd=ROOT, env=env, text=True, capture_output=True)
            self.assertEqual(process.returncode, expected)
            output = process.stdout + process.stderr
            self.assertIn(MASK, output)
            self.assertNotIn(secret, output)

    def test_persisted_evidence_and_handoff_never_contain_configured_value(self):
        import workflow

        secret = "private-synthetic-archive-value"
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp).resolve()
            (project / "source").write_text("fixture", encoding="utf-8")
            with patch.dict(os.environ, {"FIXTURE_VALUE": secret, "HAWKINS_REDACT_ENV": "FIXTURE_VALUE",
                                         "HAWKINS_SKILLS_DIR": tmp}):
                for action in (
                    ["start", "--host", "mcp", "--goal", "Check " + secret],
                    ["advance", "Discover", "Inspect source"],
                    ["advance", "Plan", "Read source", "--boundary", "filesystem"],
                    ["advance", "Execute", "Ready"],
                    ["check", "--boundary", "filesystem", "--file", "source", "--", sys.executable, "-c",
                     "import os; print(open('source').read(), os.environ['FIXTURE_VALUE'])"],
                    ["advance", "Verify", "Check passed"],
                    ["advance", "Review", "Reviewed", "--gap", "Access scope " + secret],
                    ["advance", "Handoff", "Summary for " + secret],
                ):
                    args = workflow.parser().parse_args(["task", *action])
                    state, code = workflow.execute(args, project)
                    self.assertEqual(code, 0, state)
                    self.assertNotIn(secret, json.dumps(state))
                    self.assertNotIn(secret.encode(), (project / workflow.DB).read_bytes())
            self.assertEqual(state["phase"], "Complete")
            self.assertIn("fixture " + MASK, state["evidence"][0]["summary"])

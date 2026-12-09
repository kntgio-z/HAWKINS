"""Project settings and native model plans agree across public entry points."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from core.adapters import SUPPORTED_TARGETS, render_targets
from core.config import validate_config
from core.models import resolve_models
import mcp_server

ROOT = Path(__file__).resolve().parents[1]


class IntegrationSettingsTests(unittest.TestCase):
    def compare_routes(self, project, prompt, *, config=None, model_args=(), model_fields=None):
        settings = project / ".hawkins/config.json"
        settings.parent.mkdir(exist_ok=True)
        settings.write_text(json.dumps(config or {}), encoding="utf-8")
        env = dict(os.environ, HOME=str(project), USERPROFILE=str(project), HAWKINS_SKILLS_DIR=str(project))
        process = subprocess.run(
            [sys.executable, "-B", str(ROOT / "hawkins_cli.py"), "translate", prompt,
             "--project", str(project), "--format", "json", *model_args],
            env=env, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(process.returncode, 0, (process.stdout, process.stderr))
        with patch.dict(os.environ, env):
            response = mcp_server.handle_request({
                "jsonrpc": "2.0", "id": 1, "method": "tools/call",
                "params": {"name": "translate_prompt", "arguments": {
                    "prompt": prompt, "project": str(project), **(model_fields or {}),
                }},
            })
        self.assertFalse(response["result"]["isError"], response)
        routed = json.loads(response["result"]["content"][0]["text"])
        self.assertEqual(json.loads(process.stdout), routed)
        return routed

    def test_default_disabled_and_restored_routes(self):
        prompt = "Add an end-to-end test for the API response parser"
        with TemporaryDirectory() as folder:
            project = Path(folder)
            for config, owner, selected in (
                ({}, "nancy", True),
                ({"enabled": False}, "hopper", False),
                ({"cases": {"tests_only": False}}, "hopper", False),
                ({"companions": {"ponytail": {"enabled": False}}}, "nancy", False),
                ({"companions": {"ponytail": {"features": {"code": False}}}}, "nancy", False),
                ({"companions": {"ponytail": {"features": {"code": True}}}}, "nancy", True),
            ):
                with self.subTest(config=config):
                    routed = self.compare_routes(project, prompt, config=config)
                    self.assertEqual([a["role_id"] for a in routed["assignments"]], [owner])
                    features = routed["integrations"]["features"]
                    code = next(f for f in features if f["companion"] == "ponytail" and f["feature"] == "code")
                    self.assertEqual(code["selected"], selected)
                    self.assertFalse(any(f["selected"] and f["feature"] == "debt" for f in features))
                    self.assertTrue(all(not f["executed"] for f in features))

    def test_review_and_planning_stay_read_only_through_cli_and_mcp(self):
        cases = (
            ("Review the API change", "review_audit"),
            ("Please review my parser implementation", "review_audit"),
            ("Plan the API migration", "requirements_planning"),
            ("Review authorization in the API", "access_privacy"),
            ("Could you please audit the API?", "review_audit"),
            ("Please do a review of the API", "review_audit"),
            ("/hawkins:dustin review the API change", "review_audit"),
            ("$hawkins:dustin please plan the API migration", "requirements_planning"),
        )
        with TemporaryDirectory() as folder:
            project = Path(folder)
            for prompt, category in cases:
                for config in ({}, {"enabled": False}, {"cases": {category: False}}):
                    with self.subTest(prompt=prompt, config=config):
                        routed = self.compare_routes(project, prompt, config=config)
                        self.assertEqual(routed["request_category"], category)
                        self.assertEqual(routed["execution_posture"], "read-only")
                        self.assertTrue(all(a["read_only"] for a in routed["assignments"]))
                        selected = [f for f in routed["integrations"]["features"] if f["selected"]]
                        self.assertTrue(all(f["permission"] == "read-only" for f in selected))
                        self.assertFalse(any(f["feature"] == "code" for f in selected))
            routed = self.compare_routes(project, "Build API UI feature with security review")
            self.assertEqual(routed["execution_posture"], "read-write")
            self.assertTrue(any(not a["read_only"] for a in routed["assignments"]))

    def test_model_native_plan_and_clearing_agree(self):
        host = {"selection_supported": True, "available_models": ["task-model", "review-model"], "active_model": "session-model"}
        config = {"models": {"task": "task-model", "subtasks": {"nancy": "review-model"}}}
        with TemporaryDirectory() as folder:
            project = Path(folder)
            routed = self.compare_routes(project, "Refactor API parser", config=config,
                                         model_args=("--host-models", json.dumps(host)), model_fields={"host_models": host})
            models = routed["synthesized_brief"]["models"]
            self.assertEqual(models["subtasks"]["dustin"]["parameters"], {"model": "task-model"})
            self.assertEqual(models["subtasks"]["nancy"]["parameters"], {"model": "review-model"})
            self.assertIsNone(models["task"]["effective"])
            routed = self.compare_routes(project, "Refactor API parser", config=config,
                                         model_args=("--inherit-model", "--subtask-model", "nancy=", "--host-models", json.dumps(host)),
                                         model_fields={"model": None, "subtask_models": {"nancy": None}, "host_models": host})
            self.assertTrue(all(not choice["parameters"] for choice in routed["synthesized_brief"]["models"]["subtasks"].values()))

    def test_unknown_and_unsupported_model_plans_agree(self):
        with TemporaryDirectory() as folder:
            for host, status in (({}, "availability-unknown"), ({"selection_supported": False}, "unsupported")):
                routed = self.compare_routes(Path(folder), "Refactor API parser",
                                             model_args=("--model", "chosen", "--host-models", json.dumps(host)),
                                             model_fields={"model": "chosen", "host_models": host})
                self.assertEqual(routed["synthesized_brief"]["models"]["task"]["status"], status)
                self.assertTrue(all(not choice["ready"] for choice in routed["synthesized_brief"]["models"]["subtasks"].values()))

    def test_invalid_config_and_unavailable_model_are_errors(self):
        with TemporaryDirectory() as folder:
            project = Path(folder)
            settings = project / ".hawkins/config.json"
            settings.parent.mkdir()
            for config, arguments, text in (
                ({"enabled": "false"}, {}, "enabled"),
                ({}, {"model": "missing", "host_models": {"selection_supported": True, "available_models": []}}, "unavailable"),
            ):
                settings.write_text(json.dumps(config), encoding="utf-8")
                response = mcp_server.handle_request({
                    "jsonrpc": "2.0", "id": 1, "method": "tools/call",
                    "params": {"name": "translate_prompt", "arguments": {"project": folder, "prompt": "Refactor API parser", **arguments}},
                })
                self.assertTrue(response["result"]["isError"])
                self.assertIn(text, response["result"]["content"][0]["text"])

    def test_adapters_keep_model_inheritance_and_ship_runtime_dependencies(self):
        for target in SUPPORTED_TARGETS:
            with self.subTest(target=target):
                files = render_targets([target], include_skills=True)
                profiles = [body for path, body in files.items() if path.name == "dustin.toml" or path.name in {"dustin.md", "dustin.agent.md"}]
                for profile in profiles:
                    self.assertIn("inherit", profile)
                    self.assertIn("config.json", profile)
                    self.assertNotIn('model = "', profile)
                if target in {"universal", "mcp"}:
                    for module in ("config.py", "models.py"):
                        self.assertIn(Path(".hawkins/core") / module, files)
        self.assertEqual(resolve_models(validate_config(), ["nancy"])["subtasks"]["nancy"]["parameters"], {})

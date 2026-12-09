"""Model selection is opt-in, host-validated and never reported as execution."""
import unittest

from core.models import resolve_models


class ModelSelectionTests(unittest.TestCase):
    host = dict(selection_supported=True, available_models=["parent", "small", "large"], active_model="parent")

    def test_default_emits_no_model_parameter(self):
        result = resolve_models({}, ["dustin", "nancy"], host_models=self.host)
        for choice in [result["task"], *result["subtasks"].values()]:
            self.assertEqual(choice["status"], "inherited")
            self.assertEqual(choice["effective"], "parent")
            self.assertEqual(choice["parameters"], {})
        self.assertIsNone(resolve_models({}, ["dustin"])["task"]["effective"])

    def test_task_subtask_and_clearing_inheritance(self):
        config = {"models": {"task": "small", "subtasks": {"nancy": "large"}}}
        result = resolve_models(config, ["dustin", "nancy"], host_models=self.host)
        self.assertEqual(result["subtasks"]["dustin"]["parameters"], {"model": "small"})
        self.assertEqual(result["subtasks"]["nancy"]["parameters"], {"model": "large"})
        self.assertIsNone(result["task"]["effective"])
        self.assertFalse(result["task"]["executed"])
        cleared = resolve_models(config, ["nancy"], subtask_models={"nancy": None}, host_models=self.host)
        self.assertEqual(cleared["subtasks"]["nancy"]["parameters"], {"model": "small"})
        cleared = resolve_models(config, ["nancy"], model=None, subtask_models={"nancy": None}, host_models=self.host)
        self.assertEqual(cleared["subtasks"]["nancy"]["status"], "inherited")

    def test_invalid_unavailable_unknown_and_unsupported_are_distinct(self):
        with self.assertRaisesRegex(ValueError, "nonempty"):
            resolve_models({}, [], model="")
        with self.assertRaisesRegex(ValueError, "unavailable"):
            resolve_models({}, [], model="missing", host_models=self.host)
        with self.assertRaisesRegex(ValueError, "Unknown model subtask"):
            resolve_models({}, [], subtask_models={"typo": "small"})
        unknown = resolve_models({}, ["nancy"], model="small")
        self.assertEqual(unknown["task"]["status"], "availability-unknown")
        unsupported = resolve_models({}, ["nancy"], model="small", host_models={"selection_supported": False})
        self.assertEqual(unsupported["task"]["status"], "unsupported")
        for result in (unknown, unsupported):
            self.assertFalse(result["subtasks"]["nancy"]["ready"])
            self.assertEqual(result["subtasks"]["nancy"]["parameters"], {})
            self.assertIsNone(result["subtasks"]["nancy"]["effective"])

    def test_disabling_overrides_retains_default_without_changing_settings(self):
        for config in ({"enabled": False}, {"models": {"enabled": False}}):
            result = resolve_models(config, ["nancy"], model="missing", host_models=self.host)
            self.assertEqual(result["task"]["status"], "disabled")
            self.assertEqual(result["subtasks"]["nancy"]["effective"], "parent")
            self.assertEqual(result["subtasks"]["nancy"]["parameters"], {})
        self.assertEqual(self.host["active_model"], "parent")

    def test_malformed_host_observations_fail(self):
        for host in ([], {"selection_supported": "yes"}, {"available_models": "small"},
                     {"available_models": [""]}, {"active_model": 1}, {"invented": True}):
            with self.subTest(host=host), self.assertRaises(ValueError):
                resolve_models({}, [], host_models=host)

    def test_lead_session_is_never_switched(self):
        result = resolve_models({}, ["hopper", "dustin"], model="small", host_models=self.host)
        self.assertEqual(result["subtasks"]["hopper"]["parameters"], {})
        self.assertEqual(result["subtasks"]["hopper"]["effective"], "parent")
        self.assertEqual(result["subtasks"]["dustin"]["parameters"], {"model": "small"})
        with self.assertRaisesRegex(ValueError, "Unknown model subtask"):
            resolve_models({}, ["hopper"], subtask_models={"hopper": "small"})

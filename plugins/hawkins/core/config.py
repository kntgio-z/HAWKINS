"""Optional project integration settings. Safety rules are never configurable."""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import stat

from .schema import PROTOCOLS, SPECIALISTS

CONFIG_PATH = Path(".hawkins/config.json")
CATEGORIES = (
    "feature", "application_bug", "ui_accessibility", "tests_only", "documentation",
    "refactor_performance", "requirements_planning", "access_privacy", "ci_release",
    "incident", "experiment", "review_audit", "project_setup", "diagnostics", "list_agents",
)
# Integration vocabulary, not a claim about an installed companion's commands.
FEATURES = {
    "ponytail": ("code", "review", "audit", "debt", "help", "gain"),
    "impeccable": (
        "new-work", "shape", "init", "document", "extract", "critique", "audit", "polish", "bolder",
        "quieter", "distill", "harden", "onboard", "animate", "colorize", "typeset", "layout",
        "delight", "overdrive", "clarify", "adapt", "optimize", "live", "generate", "craft",
        "teach", "pin", "unpin", "hooks", "doctor", "foundations",
    ),
}


def _object(value, path, keys):
    if not isinstance(value, dict):
        raise ValueError(f"{path} must be an object")
    if any(not isinstance(key, str) for key in value):
        raise ValueError(f"{path} setting names must be strings")
    unknown = set(value) - set(keys)
    if unknown:
        raise ValueError(f"Unknown {path} setting: {', '.join(sorted(unknown))}")


def _bool(value, path):
    if not isinstance(value, bool):
        raise ValueError(f"{path} must be true or false")
    return value


def _model(value, path):
    if value is not None and (not isinstance(value, str) or not value.strip()):
        raise ValueError(f"{path} must be a nonempty model name or null to inherit")
    return value


def validate_config(value=None, *, registry=None):
    """Validate explicit values and fill enabled defaults without losing false."""
    value = {} if value is None else deepcopy(value)
    _object(value, "config", ("enabled", "cases", "companions", "models"))
    result = {"enabled": _bool(value.get("enabled", True), "enabled"), "cases": {}, "companions": {}}
    cases = value.get("cases", {})
    _object(cases, "cases", (*PROTOCOLS, *CATEGORIES))
    result["cases"] = {name: _bool(flag, f"cases.{name}") for name, flag in cases.items()}
    companions = value.get("companions", {})
    _object(companions, "companions", FEATURES)
    for name, vocabulary in FEATURES.items():
        settings = companions.get(name, {})
        _object(settings, f"companions.{name}", ("enabled", "features", "level") if name == "ponytail" else ("enabled", "features"))
        installed = (registry or {}).get("inventory", {}).get(name, {}).get("features", {})
        features = settings.get("features", {})
        _object(features, f"companions.{name}.features", (*vocabulary, *installed))
        result["companions"][name] = {
            "enabled": _bool(settings.get("enabled", True), f"companions.{name}.enabled"),
            "features": {feature: _bool(flag, f"companions.{name}.features.{feature}") for feature, flag in features.items()},
        }
        if name == "ponytail":
            level = settings.get("level", "full")
            if level not in ("lite", "full", "ultra", "off"):
                raise ValueError("companions.ponytail.level must be lite, full, ultra or off")
            result["companions"][name]["level"] = level
    models = value.get("models", {})
    _object(models, "models", ("enabled", "task", "subtasks"))
    subtasks = models.get("subtasks", {})
    _object(subtasks, "models.subtasks", SPECIALISTS)
    result["models"] = {
        "enabled": _bool(models.get("enabled", True), "models.enabled"),
        "task": _model(models.get("task"), "models.task"),
        "subtasks": {role: _model(model, f"models.subtasks.{role}") for role, model in subtasks.items()},
    }
    return result


def load_config(root: Path, *, registry=None):
    """Read only the named workspace's ordinary config file; never follow redirects."""
    root = Path(root).absolute()
    path = root / CONFIG_PATH
    for candidate in (path, *path.parents):
        try:
            attributes = getattr(candidate.lstat(), "st_file_attributes", 0)
        except FileNotFoundError:
            attributes = 0
        if (candidate.is_symlink() or getattr(candidate, "is_junction", lambda: False)()
                or attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)):
            raise ValueError("HAWKINS config path must not use a symlink or junction")
        if candidate == root:
            break
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("HAWKINS config path must stay inside the project")
    try:
        with path.open(encoding="utf-8-sig") as stream:
            value = json.load(stream)
    except FileNotFoundError:
        return validate_config(registry=registry)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid {CONFIG_PATH.as_posix()}: JSON at line {exc.lineno}, column {exc.colno}") from None
    if value is None:
        raise ValueError("config must be an object")
    return validate_config(value, registry=registry)


def disabled_reason(config, *, protocol=None, category=None, companion=None, feature=None):
    if not config.get("enabled", True):
        return "global integration disabled"
    for case in (protocol, category):
        if case and config.get("cases", {}).get(case) is False:
            return f"case {case} disabled"
    if companion:
        settings = config.get("companions", {}).get(companion, {})
        if not settings.get("enabled", True):
            return f"companion {companion} disabled"
        if companion == "ponytail" and settings.get("level") == "off":
            return "ponytail level off"
        aliases = {"teach": "init", "craft": "new-work"} if companion == "impeccable" else {}
        for action in (feature, aliases.get(feature)):
            if action and settings.get("features", {}).get(action) is False:
                return f"feature {companion}.{action} disabled"
    return None


def integration_enabled(config, **scope):
    return disabled_reason(config, **scope) is None

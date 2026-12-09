"""Plan optional native host model parameters; never switch or execute a model."""
from __future__ import annotations

from .schema import LEAD_SPEC, SPECIALISTS

UNSET = object()


def _choice(value, label):
    if value is not None and (not isinstance(value, str) or not value.strip()):
        raise ValueError(f"{label} must be a nonempty model name or null to inherit")
    return value


def resolve_models(config, role_ids, *, model=UNSET, subtask_models=None, host_models=None):
    """Resolve task -> subtask inheritance using explicit host capability observations."""
    settings = config.get("models", {})
    task = _choice(settings.get("task") if model is UNSET else model, "model")
    overrides = dict(settings.get("subtasks", {}))
    if subtask_models is not None:
        if not isinstance(subtask_models, dict):
            raise ValueError("subtask_models must map role IDs to model names or null")
        overrides.update(subtask_models)
    for role, value in overrides.items():
        if role not in SPECIALISTS:
            raise ValueError(f"Unknown model subtask role: {role}")
        _choice(value, f"subtask_models.{role}")

    host = {} if host_models is None else host_models
    if not isinstance(host, dict) or set(host) - {"selection_supported", "available_models", "active_model"}:
        raise ValueError("host_models expects selection_supported, available_models and active_model only")
    supported = host.get("selection_supported")
    available = host.get("available_models")
    active = _choice(host.get("active_model"), "host_models.active_model")
    if supported is not None and type(supported) is not bool:
        raise ValueError("host_models.selection_supported must be boolean")
    if available is not None and (not isinstance(available, list) or
                                  any(not isinstance(v, str) or not v.strip() for v in available)):
        raise ValueError("host_models.available_models must be a list of nonempty model names or null")
    enabled = config.get("enabled", True) and settings.get("enabled", True)

    def selection(requested, source):
        result = dict(requested=requested, source=source, effective=None, executed=False,
                      parameters={}, ready=True)
        if requested is None:
            result.update(status="inherited", effective=active,
                          reason="Inherit the active parent/session model; emit no model parameter.")
        elif not enabled:
            result.update(status="disabled", source="session", effective=active,
                          reason="Model overrides disabled; inherit the active session model.")
        elif supported is False:
            result.update(status="unsupported", ready=False,
                          reason="Host cannot select models. Clear the override to elect inheritance before delegation.")
        elif supported is not True or available is None:
            result.update(status="availability-unknown", ready=False,
                          reason="Host model availability or selection support is unknown; validate before delegation.")
        elif requested not in available:
            raise ValueError(f"Model '{requested}' is unavailable in the host-reported choices; clear or choose an available override")
        else:
            result.update(status="planned", parameters={"model": requested},
                          reason="Validated native model parameter for delegation; execution and effective model are unconfirmed.")
        return result

    task_selection = selection(task, "task" if task is not None else "session")
    subtasks = {}
    for role in role_ids:
        if role == LEAD_SPEC.id:
            subtasks[role] = selection(None, "session")
            subtasks[role]["reason"] = "The lead session stays unchanged; task model parameters apply only to delegated specialists."
            continue
        requested = overrides.get(role)
        source = "subtask" if requested is not None else task_selection["source"]
        subtasks[role] = selection(requested if requested is not None else task, source)
    return dict(enabled=bool(enabled), task=task_selection, subtasks=subtasks)

"""Read host skill metadata at task start. No command or hook is executed."""
import os
from pathlib import Path
import re
import stat

from .config import FEATURES, disabled_reason


# Locations relative to a workspace or user home. Hosts with no known skill
# layout can still advertise capabilities through the explicit registry path.
_LAYOUTS = {
    "universal": (".agents/skills",),
    "codex": (".agents/skills", ".codex/skills"),
    "claude": (".claude/skills",),
    "cursor": (".cursor/skills", ".agents/skills"),
    "gemini": (".gemini/skills", ".agents/skills"),
    "copilot": (".github/skills", ".agents/skills"),
    "opencode": (".opencode/skills", ".agents/skills"),
    "windsurf": (".windsurf/skills",),
    "antigravity": (".agents/skills", ".agent/skills"),
}


def _skill(directories, name, known_layout):
    uncertain = not known_layout
    for directory in directories:
        marker = directory / name / "SKILL.md"
        try:
            if not stat.S_ISREG(marker.stat().st_mode):
                continue
            with marker.open("rb") as stream:
                header = stream.read(65536).decode("utf-8-sig", errors="replace")
            lines = header.splitlines()
            if lines and lines[0].strip() == "---" and "---" in lines[1:]:
                metadata = lines[1:lines.index("---", 1)]
                if any(re.fullmatch(rf"""name:\s*(['"]?){name}\1\s*""", line) for line in metadata):
                    return "available", header
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError:
            uncertain = True
    return ("unknown" if uncertain else "unavailable"), ""


def _status(directories, name, known_layout):
    return _skill(directories, name, known_layout)[0]


def _inventory(directories, known_layout):
    """Read advertised commands, not executables, hooks or arbitrary references."""
    inventory = {}
    for name in FEATURES:
        status, text = _skill(directories, name, known_layout)
        features = {}
        aliases = {}
        if name == "ponytail":
            features["code"] = status
            for feature in FEATURES[name][1:]:
                features[feature] = _status(directories, f"ponytail-{feature}", known_layout)
            levels = [level for level in ("lite", "full", "ultra", "off")
                      if re.search(rf"\b{level}\b", text)]
        else:
            # The Commands table is the installed version's authoritative inventory.
            for line in text.splitlines():
                match = re.match(r"\|\s*`([a-z][a-z-]*)(?:\s[^`]*)?`\s*\|", line)
                if match:
                    features[match.group(1)] = "available"
            if "reference/new-work.md" in text:
                features["new-work"] = "available"
            for command in ("pin", "unpin", "hooks", "doctor", "foundations"):
                if re.search(rf"\bimpeccable\s+{command}\b|\*\*{command.title()}(?:\s*/|:)", text):
                    features[command] = "available"
            if "Pin / Unpin" in text:
                features.update(pin="available", unpin="available")
            if re.search(r"`teach`\s+aliases\s+`init`", text):
                aliases["teach"] = "init"
                features["teach"] = features.get("init", "unknown")
            if "craft" in features and re.search(r"[Dd]eprecated alias", text):
                aliases["craft"] = "new-work"
            levels = []
        inventory[name] = {"status": status, "features": features, "aliases": aliases, "levels": levels}
    return inventory


def probe(root: Path, host: str) -> dict:
    host = host.strip().lower()
    layouts = _LAYOUTS.get(host, ())
    directories = [Path(root) / layout for layout in layouts]
    try:
        directories.extend(Path.home() / layout for layout in layouts)
        known_layout = bool(layouts)
    except RuntimeError:
        known_layout = False
    if host == "codex" and os.environ.get("CODEX_HOME"):
        directories.append(Path(os.environ["CODEX_HOME"]) / "skills")
    if os.environ.get("HAWKINS_SKILLS_DIR"):
        directories.append(Path(os.environ["HAWKINS_SKILLS_DIR"]))
        known_layout = True
    capabilities = {name: _status(directories, name, known_layout) for name in ("impeccable", "ponytail")}
    missing = [f"{name} ({status})" for name, status in capabilities.items() if status != "available"]
    notices = ["Using built-in checks for " + ", ".join(missing) + "."] if missing else []
    tools = {name: _status(directories, name, known_layout)
             for name in ("ponytail-review", "ponytail-audit", "ponytail-debt", "ponytail-help", "ponytail-gain")}
    return {"host": host, "capabilities": capabilities, "tools": tools, "notices": notices,
            "inventory": _inventory(directories, known_layout)}


UI_EXTENSIONS = {".css", ".html", ".jsx", ".tsx", ".vue", ".svelte", ".scss", ".sass"}
CODE_EXTENSIONS = UI_EXTENSIONS | {
    ".py", ".js", ".ts", ".mjs", ".cjs", ".rs", ".go", ".c", ".h", ".cpp", ".java",
    ".kt", ".cs", ".swift", ".rb", ".php", ".dart", ".sh", ".ps1", ".sql",
}


def scope_reviews(state, paths=()):
    """Baseline responsibilities follow scope, independently of optional reports."""
    files = list(paths)
    for record in state["evidence"]:
        files.extend(record.get("files", []))
    extensions = {Path(path).suffix.lower() for path in files}
    work = state.get("work", [])
    ui = "ui" in work or "rendering" in state["boundaries"] or bool(extensions & UI_EXTENSIONS)
    code = ui or "code" in work or bool(extensions & CODE_EXTENSIONS)
    applicable = set()
    if ui:
        applicable.add("ui")
    if code:
        applicable.add("review")
    return applicable


def task_reviews(state):
    """Select reports explicitly; discovery never adds completion requirements."""
    actions = {"ui": ("impeccable", "audit"), "review": ("ponytail", "review"), "debt": ("ponytail", "debt")}
    selected = {source for source in state.get("reviews", [])
                if not disabled_reason(state.get("config", {}), protocol=state.get("protocol_id", state.get("protocol")),
                                       category=state.get("request_category", state.get("category")), companion=actions[source][0],
                                       feature=actions[source][1])}
    reports = {record["source"]: record for record in state.get("previous_evidence", []) + state["evidence"]
               if record.get("source") in {"ui", "review", "debt"}}
    selected.update(source for source, report in reports.items() if report.get("outstanding"))
    registry = state["registry"]
    tools = registry.get("tools", {})
    availability = {
        "ui": registry["capabilities"]["impeccable"],
        "review": ("available" if registry["capabilities"]["ponytail"] == "available"
                   else tools.get("ponytail-review", "unavailable")),
        "debt": tools.get("ponytail-debt", "unavailable"),
    }
    inventory = registry.get("inventory", {})
    for source, (name, feature) in actions.items():
        if name in inventory:
            advertised = inventory[name]
            availability[source] = advertised.get("features", {}).get(feature, "unknown")
    return {name: availability[name] for name in sorted(selected)}


def companion_request(prompt):
    """Recognize a direct companion call without interpreting an ordinary task as one."""
    match = re.match(r"^[/$]?(ponytail|impeccable)(?:\s*:\s*\1)?(?:[- ]+([a-z][a-z-]*))?(?:\s|$)", prompt, re.I)
    if not match:
        return None
    name, feature = match.group(1).lower(), (match.group(2) or "").lower()
    if name == "ponytail" and feature in ("", "lite", "full", "ultra", "off"):
        return name, "code"
    if feature in FEATURES[name] or name == "impeccable" and not feature:
        return name, feature
    return None


def ui_assessment(prompt):
    """Share leading assessment intent between safety posture and optional UI selection."""
    head = re.sub(r"^[/$]hawkins(?:\s*:\s*\w+)?\s+", "", prompt, flags=re.I)
    head = re.sub(r"^(?:(?:please|(?:can|could|would)\s+you)\s+)+", "", head, flags=re.I)
    if re.match(r"(?:audit\b|(?:check|review)\s+accessibility\b)", head, re.I):
        return "audit"
    if re.match(r"(?:critique|review)\b|(?:do|give|provide)\s+(?:me\s+)?(?:an?\s+)?(?:ux\s+|design\s+)?(?:review|critique|assessment)\b", head, re.I):
        return "critique"
    if re.match(r"(?:plan|shape)(?:\s|$)", head, re.I):
        return "shape"
    return None


def feature_plan(prompt, category, protocol, read_only, config, registry=None):
    """Resolve optional actions as host instructions. Selection is never execution."""
    registry = registry or {}
    inventory = registry.get("inventory", {})
    explicit = set()
    ponytail_call = re.search(r"(?:[/$])?\bponytail(?:\s*:\s*ponytail)?(?:\s+(lite|full|ultra|off))?(?=\s|$)", prompt, re.I)
    requested_level = ponytail_call.group(1).lower() if ponytail_call and ponytail_call.group(1) else None
    configured_level = config.get("companions", {}).get("ponytail", {}).get("level", "full")
    level = "off" if "off" in (configured_level, requested_level) else requested_level or configured_level
    direct = companion_request(prompt)
    if ponytail_call and (not direct or direct == ("ponytail", "code")):
        explicit.add(("ponytail", "code"))
    for name, vocabulary in FEATURES.items():
        installed = inventory.get(name, {}).get("features", {})
        for feature in set(vocabulary) | set(installed):
            if name == "ponytail":
                syntax = r"ponytail(?:\s*:\s*ponytail)?(?:-|\s+)" + re.escape(feature)
            else:
                syntax = r"impeccable(?:\s*:\s*impeccable)?\s+" + re.escape(feature)
            if re.search(rf"\b{syntax}\b", prompt, re.I):
                explicit.add((name, feature))
    if re.search(r"\b(?:debt\s+(?:inventory|ledger)|list\s+(?:the\s+)?shortcuts)\b", prompt, re.I):
        explicit.add(("ponytail", "debt"))
    if re.search(r"\b(?:audit|review)\s+(?:this|the|whole|entire)\s+(?:whole\s+)?(?:repo|repository|codebase)\b", prompt, re.I):
        explicit.add(("ponytail", "audit"))
    selected = set(explicit)
    if not direct and not read_only and category in {"feature", "application_bug", "tests_only", "refactor_performance", "access_privacy", "ci_release", "experiment", "incident", "ui_accessibility"}:
        selected.add(("ponytail", "code"))
    ui_scope = category not in {"tests_only", "documentation"} and (
        category == "ui_accessibility" or re.search(
            r"\b(?:ui|ux|frontend|component|button|checkbox|form|modal|dialog|layout|css|responsive|"
            r"viewport|screen|page|dashboard|accessibility|accessible|keyboard|contrast|typography)\b", prompt, re.I))
    if not direct and ui_scope and not any(name == "impeccable" for name, _ in selected):
        implied = {
            "new-work": r"\b(?:build|create|redesign|replace)\b|\bnew\s+(?:ui|screen|page|dashboard|component|form|surface)\b",
            "adapt": r"responsive|different devices|screen sizes",
            "harden": r"edge cases|error states|internationali[sz]",
            "optimize": r"performance|optimi[sz]e|slow",
            "animate": r"animat|motion", "typeset": r"typograph|fonts?",
            "layout": r"spacing|layout", "colorize": r"colou?r",
            "clarify": r"copy|labels|wording", "onboard": r"onboard|first.run",
            "distill": r"simplif|distill", "extract": r"design system|extract",
            "bolder": r"bolder|bland", "quieter": r"quieter|overstimulat",
            "delight": r"delight|personality", "overdrive": r"overdrive",
        }
        feature = ui_assessment(prompt) or ("shape" if category == "requirements_planning" else
                   next((name for name, pattern in implied.items() if re.search(pattern, prompt, re.I)),
                        "audit" if read_only else "polish"))
        selected.add(("impeccable", feature))
    assessment_selected = any(name == "impeccable" and feature in {"critique", "audit", "shape"}
                        for name, feature in selected)
    if not direct and category == "review_audit" and ("ponytail", "audit") not in selected and not assessment_selected:
        selected.add(("ponytail", "review"))
    plan = []
    assessment = {"critique", "audit", "shape"}
    for name, vocabulary in FEATURES.items():
        advertised = inventory.get(name, {})
        for feature in sorted(set(vocabulary) | set(advertised.get("features", {}))):
            requested = (name, feature) in selected
            permission = "read-only" if (name == "ponytail" and (feature != "code" or read_only)
                                         or name == "impeccable" and feature in assessment) else "read-write"
            reason = disabled_reason(config, protocol=protocol, category=category, companion=name, feature=feature)
            if name == "ponytail" and level == "off":
                reason = reason or "ponytail level off"
            enabled = reason is None
            if read_only and permission != "read-only" and requested:
                reason = reason or "read-only assignment; retain built-in assessment only"
            allowed = not (read_only and permission != "read-only")
            status = advertised.get("features", {}).get(feature)
            if status is None:
                status = "unavailable" if advertised.get("status") == "unavailable" else "unknown"
                if name == "impeccable" and advertised.get("features"):
                    status = "unavailable"
            if reason is None:
                reason = ("selected; host must read the installed playbook and record actual results"
                          if requested else "not applicable to this task")
                if requested and status != "available":
                    reason = f"selected but {status}; use relevant built-in checks and report the limitation"
            owner = ({"review": "nancy", "audit": "nancy", "debt": "nancy", "help": "robin", "gain": "hopper"}.get(feature)
                     or {"tests_only": "nancy", "ui_accessibility": "max", "documentation": "robin",
                         "requirements_planning": "mike", "ci_release": "steve"}.get(category, "dustin")) if name == "ponytail" else {
                "shape": "mike", "init": "mike", "teach": "mike", "document": "robin", "clarify": "robin",
                "audit": "nancy", "critique": "hopper",
            }.get(feature, "max")
            plan.append({"companion": name, "feature": feature, "owner": owner,
                         "permission": permission, "enabled": enabled, "applicable": requested,
                         "selected": enabled and requested and allowed, "availability": status,
                         "executed": False, "reason": reason,
                         "requires_explicit_authorization": feature in {"init", "teach", "hooks", "pin", "unpin", "doctor", "foundations"},
                         "evidence": "actual host findings and current-input checks; metadata is not execution",
                         **({"level": level, "requested_level": requested_level} if name == "ponytail" else {})})
    return plan


def guidance(state, root):
    applicable = scope_reviews(state)
    selected = task_reviews(state)
    phase = state["phase"]
    prompts = []
    if "review" in applicable and phase == "Execute":
        prompts.append("Apply AGENTS.md shared rule 1 to the changed code.")
    if "ui" in applicable and phase in ("Execute", "Verify"):
        names = ("PRODUCT.md", "DESIGN.md", ".impeccable.md")
        context = [name for name in names if (root / name).is_file()
                   and (root / name).resolve().is_relative_to(root)]
        if context:
            prompts.append("Read project design context: " + ", ".join(context))
        elif selected.get("ui") == "available":
            prompts.append("Design context missing. Ask the user about /impeccable init before initialization.")
        prompts.append("Apply AGENTS.md shared rule 2 and check keyboard, focus and responsive rendering.")
        if selected.get("ui") == "available" and phase == "Verify":
            prompts.append("Record the host's UI hook findings with companion ui before advancing Verify.")
    if "review" in applicable and phase == "Review":
        prompts.append("Inspect the changed code and its callers using AGENTS.md shared rule 1.")
    if phase == "Review":
        if selected.get("review") == "available":
            prompts.append("Request /ponytail-review in the host and record its findings with companion review.")
        if selected.get("debt") == "available":
            prompts.append("Request /ponytail-debt in the host and record its shortcut markers with companion debt.")
    return prompts

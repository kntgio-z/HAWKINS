"""Project inspection and Q&A setup for HAWKINS.

Scans a project read-only, runs a focused Q&A for gaps, and renders `.hawkins.md`
so future `/hawkins` calls load project context without repeating setup.
Python 3.10+, standard library only.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Callable

from .adapters import SUPPORTED_TARGETS
from .context import resolve_context

HARNESS_MARKERS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("codex", (".codex",)),
    ("claude", (".claude", "CLAUDE.md")),
    ("cursor", (".cursor",)),
    ("gemini", (".gemini", "GEMINI.md")),
    ("copilot", (".github/copilot-instructions.md", ".github/agents")),
    ("opencode", (".opencode",)),
    ("windsurf", (".windsurf",)),
    ("antigravity", (".agents/rules", ".agents/agents", ".agent")),
    ("mcp", (".hawkins/mcp_server.py",)),
    ("universal", ("AGENTS.md", ".agents", ".hawkins/workflow.json")),
)

CONTEXT_FILES = ("README.md", "PRODUCT.md", "DESIGN.md", ".impeccable.md", ".hawkins.md")
VOICE_MODES = ("adaptive", "neutral", "themed")


@dataclass(frozen=True)
class SetupQuestion:
    key: str
    prompt: str
    hint: str


SETUP_QUESTIONS: tuple[SetupQuestion, ...] = (
    SetupQuestion(
        key="targets",
        prompt="Which agent harness(es) do you use here? (comma-separated)",
        hint=f"Options: {', '.join(SUPPORTED_TARGETS)}, all. Press Enter to keep the detected selection.",
    ),
    SetupQuestion(
        key="project_summary",
        prompt="What does this project do and who is it for? (1-2 sentences)",
        hint="Press Enter to keep the detected workspace description.",
    ),
    SetupQuestion(
        key="boundaries",
        prompt="Any project-specific constraints or protected areas we should know about?",
        hint="e.g. preserve webhook idempotency; never run production migrations. Standard safeguards always remain.",
    ),
    SetupQuestion(
        key="verification",
        prompt="Which command should verify changes?",
        hint="No checks were detected. Enter a test, lint, or build command, or keep the general guidance.",
    ),
)


def _detect_stack_and_commands(project: Path) -> tuple[list[str], list[str]]:
    stacks: list[str] = []
    commands: list[str] = []

    pkg_path = project / "package.json"
    if pkg_path.is_file():
        stacks.append("Node.js (package.json)")
        try:
            pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pkg = {}
        scripts = pkg.get("scripts") if isinstance(pkg, dict) else None
        if isinstance(scripts, dict):
            runner = "pnpm" if (project / "pnpm-lock.yaml").is_file() else (
                "yarn" if (project / "yarn.lock").is_file() else "npm run"
            )
            for name in ("test", "lint", "typecheck", "build"):
                if isinstance(scripts.get(name), str) and scripts[name].strip():
                    cmd = "npm test" if runner == "npm run" and name == "test" else f"{runner} {name}"
                    commands.append(cmd)

    pyproject = project / "pyproject.toml"
    if pyproject.is_file() or (project / "requirements.txt").is_file():
        stacks.append("Python")
        uses_pytest = (
            (project / "pytest.ini").is_file()
            or (project / "tests" / "conftest.py").is_file()
            or (project / "conftest.py").is_file()
        )
        if not uses_pytest and pyproject.is_file():
            try:
                uses_pytest = "[tool.pytest" in pyproject.read_text(encoding="utf-8")
            except OSError:
                uses_pytest = False
        if uses_pytest:
            commands.append("pytest")
        elif (project / "tests").is_dir():
            commands.append("python -m unittest discover -s tests -v")
        elif pyproject.is_file():
            commands.append("pytest")

    if (project / "Cargo.toml").is_file():
        stacks.append("Rust (Cargo.toml)")
        commands.append("cargo test")

    if (project / "go.mod").is_file():
        stacks.append("Go (go.mod)")
        commands.append("go test ./...")

    if (project / ".github" / "workflows").is_dir():
        stacks.append("GitHub Actions")

    return stacks, list(dict.fromkeys(commands))


def inspect_project(project: Path) -> dict[str, object]:
    """Scan a project read-only to seed defaults for the HAWKINS setup Q&A."""
    detected_harnesses: list[str] = []
    for target, markers in HARNESS_MARKERS:
        for rel in markers:
            candidate = project / rel
            if candidate.exists():
                detected_harnesses.append(target)
                break

    stacks, commands = _detect_stack_and_commands(project)
    context_files = [name for name in CONTEXT_FILES if (project / name).is_file()]
    context = resolve_context(project)
    if context.path is not None and context.source == "external":
        context_files.append(f"{context.path} (external HAWKINS context)")

    return {
        "project_name": project.name or "project",
        "detected_harnesses": detected_harnesses or ["universal"],
        "stacks": stacks,
        "suggested_commands": commands,
        "context_files": context_files,
        "has_hawkins_md": context.path is not None,
    }


def _normalize_targets(raw: str | list[str], fallback: list[str]) -> list[str]:
    if isinstance(raw, str):
        items = [part.strip().lower() for part in raw.split(",") if part.strip()]
    else:
        items = [str(part).strip().lower() for part in raw if str(part).strip()]
    if not items:
        return list(fallback)
    valid = set(SUPPORTED_TARGETS) | {"all"}
    unknown = [item for item in items if item not in valid]
    if unknown:
        raise ValueError(
            f"Unknown target '{unknown[0]}'. Choose from: {', '.join(SUPPORTED_TARGETS)}, all"
        )
    return list(dict.fromkeys(items))


def _normalize_bool(raw: object) -> bool:
    if isinstance(raw, bool):
        return raw
    text = str(raw).strip().lower()
    if text in {"y", "yes", "true", "1"}:
        return True
    if text in {"n", "no", "false", "0"}:
        return False
    raise ValueError("include_workflow requires a boolean")


def default_answers(
    inspection: dict[str, object],
    *,
    targets: list[str] | None = None,
    output_mode: str = "adaptive",
) -> dict[str, object]:
    """Build baseline answers from repository inspection and optional CLI flags."""
    detected = list(inspection.get("detected_harnesses") or ["universal"])
    chosen_targets = _normalize_targets(targets if targets is not None else detected, detected)
    commands = list(inspection.get("suggested_commands") or [])
    stacks = list(inspection.get("stacks") or [])
    project_name = str(inspection.get("project_name") or "this project")
    stack_note = f" ({', '.join(stacks)})" if stacks else ""
    include_workflow = any(t in {"universal", "mcp", "all"} for t in chosen_targets)

    return {
        "project_name": project_name,
        "targets": chosen_targets,
        "output_mode": output_mode if output_mode in VOICE_MODES else "adaptive",
        "project_summary": f"Engineering workspace for {project_name}{stack_note}.",
        "invariants": "Preserve existing public APIs, authorization checks, data integrity, accessibility, and unrelated local edits.",
        "verification": "; ".join(commands) if commands else "Run the narrowest relevant test, lint, and build checks.",
        "boundaries": "Stay read-only on reviews and incidents; do not mutate production, credentials, or external services without explicit approval.",
        "include_workflow": include_workflow,
        "stacks": stacks,
        "context_files": list(inspection.get("context_files") or []),
    }


def run_interactive_qa(
    project: Path,
    *,
    targets: list[str] | None = None,
    output_mode: str = "adaptive",
    accept_defaults: bool = False,
    preset: dict[str, object] | None = None,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> dict[str, object]:
    """Run the HAWKINS setup Q&A (or apply preset/default answers non-interactively)."""
    inspection = inspect_project(project)
    answers = default_answers(inspection, targets=targets, output_mode=output_mode)

    if preset is not None:
        if not accept_defaults:
            required = {"project_summary", "boundaries"}
            if targets is None:
                required.add("targets")
            if not inspection["suggested_commands"]:
                required.add("verification")
            missing = required - preset.keys()
            if missing:
                raise ValueError("Missing setup answers: " + ", ".join(sorted(missing)) +
                                 ". Supply the answers or use --yes to accept detected defaults.")
        allowed = {"targets", "output_mode", "include_workflow", "project_summary", "invariants", "verification", "boundaries"}
        unknown = preset.keys() - allowed
        if unknown:
            raise ValueError(f"Unknown setup answer: {sorted(unknown)[0]}")
        for key, value in preset.items():
            if value is None:
                raise ValueError(f"Missing value for {key}")
            if key == "targets":
                items = value.split(",") if isinstance(value, str) else value
                if not isinstance(items, list) or not items or not all(isinstance(t, str) and t.strip() for t in items):
                    raise ValueError("targets requires a nonempty selection")
                answers["targets"] = _normalize_targets(items, answers["targets"])  # type: ignore[arg-type]
                if "include_workflow" not in preset:
                    answers["include_workflow"] = any(t in {"universal", "mcp", "all"} for t in answers["targets"])
            elif key == "output_mode" and isinstance(value, str):
                mode = value.strip().lower()
                if mode not in VOICE_MODES:
                    raise ValueError(f"Unsupported output_mode '{value}'. Choose from: {', '.join(VOICE_MODES)}")
                answers["output_mode"] = mode
            elif key == "include_workflow":
                answers["include_workflow"] = _normalize_bool(value)
            elif key in {"project_summary", "invariants", "verification", "boundaries"} and isinstance(value, str) and value.strip():
                answers[key] = value.strip()
            else:
                raise ValueError(f"Unsupported setup answer: {key}")
        return answers

    if accept_defaults:
        return answers

    output_fn(f"Scanned {project.name or project}:")
    output_fn(f"  Detected harnesses: {', '.join(inspection['detected_harnesses'])}")  # type: ignore[arg-type]
    if inspection["stacks"]:
        output_fn(f"  Detected stack:     {', '.join(inspection['stacks'])}")  # type: ignore[arg-type]
    if inspection["suggested_commands"]:
        output_fn(f"  Suggested checks:   {'; '.join(inspection['suggested_commands'])}")  # type: ignore[arg-type]
    if inspection["context_files"]:
        output_fn(f"  Context files:      {', '.join(inspection['context_files'])}")  # type: ignore[arg-type]
    output_fn("")
    output_fn(f"  Selected harnesses: {', '.join(answers['targets'])}")
    output_fn(f"  Output voice:       {answers['output_mode']}")
    output_fn("Use --target / --output-mode to change configuration; --answers can override detected checks.")
    output_fn("Press Enter to accept the bracketed default for any question.")

    for q in SETUP_QUESTIONS:
        if q.key == "targets" and targets is not None:
            continue
        if q.key == "verification" and inspection["suggested_commands"]:
            continue
        current = answers[q.key]
        output_fn(f"\n{q.prompt}")
        output_fn(f"  {q.hint}")
        display = ",".join(current) if q.key == "targets" else current
        raw = input_fn(f"  [{display}] > ").strip()
        if q.key == "targets":
            answers["targets"] = _normalize_targets(raw, current)
            answers["include_workflow"] = any(t in {"universal", "mcp", "all"} for t in answers["targets"])
        elif raw:
            answers[q.key] = f"{current} {raw}" if q.key == "boundaries" else raw

    return answers


def effective_targets(answers: dict[str, object]) -> list[str]:
    """Return deduplicated targets including optional workflow/MCP targets."""
    selected = list(answers.get("targets") or ["universal"])  # type: ignore[arg-type]
    if answers.get("include_workflow") and "all" not in selected:
        if "universal" not in selected:
            selected.append("universal")
        if "mcp" not in selected:
            selected.append("mcp")
    return list(dict.fromkeys(selected))


def render_hawkins_md(answers: dict[str, object]) -> str:
    """Render the persistent `.hawkins.md` project setup and Q&A context file."""
    targets = effective_targets(answers)
    output_mode = str(answers.get("output_mode") or "adaptive")
    project_name = str(answers.get("project_name") or "Project")
    summary = str(answers.get("project_summary") or "").strip()
    invariants = str(answers.get("invariants") or "").strip()
    verification = str(answers.get("verification") or "").strip()
    boundaries = str(answers.get("boundaries") or "").strip()
    include_workflow = bool(answers.get("include_workflow")) or any(
        t in {"universal", "mcp", "all"} for t in targets
    )
    stacks = list(answers.get("stacks") or [])  # type: ignore[arg-type]

    stack_line = ", ".join(stacks) if stacks else "Not detected"
    targets_line = ", ".join(targets)
    workflow_line = "enabled (`.hawkins/workflow.py`, `.hawkins/mcp_server.py`)" if include_workflow else "not installed"

    return (
        "# HAWKINS Project Setup\n\n"
        "> Loaded automatically by `$hawkins`, `/hawkins`, and HAWKINS agents. "
        "Send `$hawkins init` or `/hawkins init` in agent chat to update.\n\n"
        "## Configuration\n\n"
        f"- **Project:** {project_name}\n"
        f"- **Harnesses:** {targets_line}\n"
        f"- **Output voice:** `{output_mode}`\n"
        f"- **Detected stack:** {stack_line}\n"
        f"- **Local workflow & MCP:** {workflow_line}\n\n"
        "## Project Context & Invariants\n\n"
        f"- **Purpose & users:** {summary}\n"
        f"- **Critical invariants:** {invariants}\n\n"
        "## Verification Commands\n\n"
        f"- **Canonical checks:** `{verification}`\n\n"
        "## Protected Boundaries\n\n"
        f"- **Do not touch without approval:** {boundaries}\n\n"
    )

"""Read host skill metadata at task start. No command or hook is executed."""
import os
from pathlib import Path
import re
import stat


# Locations relative to a workspace or user home. Hosts with no known skill
# layout can still advertise capabilities through the explicit registry path.
_LAYOUTS = {
    "universal": (".agents/skills",),
    "codex": (".agents/skills", ".codex/skills"),
    "codex-marketplace": (".agents/skills", ".codex/skills"),
    "claude": (".claude/skills",),
    "cursor": (".cursor/skills", ".agents/skills"),
    "gemini": (".gemini/skills", ".agents/skills"),
    "copilot": (".github/skills", ".agents/skills"),
    "opencode": (".opencode/skills", ".agents/skills"),
    "windsurf": (".windsurf/skills",),
    "antigravity": (".agent/skills",),
}


def _status(directories, name, known_layout):
    uncertain = not known_layout
    for directory in directories:
        marker = directory / name / "SKILL.md"
        try:
            if not stat.S_ISREG(marker.stat().st_mode):
                continue
            with marker.open("rb") as stream:
                header = stream.read(8192).decode("utf-8-sig", errors="replace")
            lines = header.splitlines()
            if lines and lines[0].strip() == "---" and "---" in lines[1:]:
                metadata = lines[1:lines.index("---", 1)]
                if any(re.fullmatch(rf"""name:\s*(['"]?){name}\1\s*""", line) for line in metadata):
                    return "available"
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError:
            uncertain = True
    return "unknown" if uncertain else "unavailable"


def probe(root: Path, host: str) -> dict:
    host = host.strip().lower()
    layouts = _LAYOUTS.get(host, ())
    directories = [Path(root) / layout for layout in layouts]
    try:
        directories.extend(Path.home() / layout for layout in layouts)
        known_layout = bool(layouts)
    except RuntimeError:
        known_layout = False
    if host in ("codex", "codex-marketplace") and os.environ.get("CODEX_HOME"):
        directories.append(Path(os.environ["CODEX_HOME"]) / "skills")
    if os.environ.get("HAWKINS_SKILLS_DIR"):
        directories.append(Path(os.environ["HAWKINS_SKILLS_DIR"]))
        known_layout = True
    capabilities = {name: _status(directories, name, known_layout) for name in ("impeccable", "ponytail")}
    missing = [f"{name} ({status})" for name, status in capabilities.items() if status != "available"]
    notices = ["Using built-in checks for " + ", ".join(missing) + "."] if missing else []
    tools = {name: _status(directories, name, known_layout)
             for name in ("ponytail-review", "ponytail-debt")}
    return {"host": host, "capabilities": capabilities, "tools": tools, "notices": notices}


UI_EXTENSIONS = {".css", ".html", ".jsx", ".tsx", ".vue", ".svelte", ".scss", ".sass"}
CODE_EXTENSIONS = UI_EXTENSIONS | {
    ".py", ".js", ".ts", ".mjs", ".cjs", ".rs", ".go", ".c", ".h", ".cpp", ".java",
    ".kt", ".cs", ".swift", ".rb", ".php", ".dart", ".sh", ".ps1", ".sql",
}


def task_reviews(state, paths=()):
    """Use declared task scope and verified files. Explicit scope covers other languages."""
    files = list(paths)
    for record in state["evidence"]:
        files.extend(record.get("files", []))
    extensions = {Path(path).suffix.lower() for path in files}
    work = state.get("work", [])
    ui = "ui" in work or "rendering" in state["boundaries"] or bool(extensions & UI_EXTENSIONS)
    code = ui or "code" in work or bool(extensions & CODE_EXTENSIONS)
    registry = state["registry"]
    applicable = {}
    if ui:
        applicable["ui"] = registry["capabilities"]["impeccable"]
    if code:
        tools = registry.get("tools", {})
        applicable["review"] = ("available" if registry["capabilities"]["ponytail"] == "available"
                                else tools.get("ponytail-review", "unavailable"))
        applicable["debt"] = tools.get("ponytail-debt", "unavailable")
    return applicable


def guidance(state, root):
    applicable = task_reviews(state)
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
        elif applicable["ui"] == "available":
            prompts.append("Design context missing. Ask the user about /impeccable init before initialization.")
        prompts.append("Apply AGENTS.md shared rule 2 and check keyboard, focus and responsive rendering.")
        if applicable["ui"] == "available" and phase == "Verify":
            prompts.append("Record the host's UI hook findings with companion ui before advancing Verify.")
    if "review" in applicable and phase == "Review":
        prompts.append("Inspect the changed code and its callers using AGENTS.md shared rule 1.")
        if applicable["review"] == "available":
            prompts.append("Request /ponytail-review in the host and record its findings with companion review.")
        if applicable["debt"] == "available":
            prompts.append("Request /ponytail-debt in the host and record its shortcut markers with companion debt.")
    return prompts

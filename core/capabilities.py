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
    return {"host": host, "capabilities": capabilities, "notices": notices}

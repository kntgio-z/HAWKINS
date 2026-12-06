"""Measure generated project-guide bodies as UTF-8 bytes with LF line endings."""
from pathlib import Path

from .adapters import SUPPORTED_TARGETS, render_targets


GUIDES = {
    "universal": "AGENTS.md",
    "codex": "AGENTS.md",
    "claude": "CLAUDE.md",
    "cursor": ".cursor/rules/hawkins-middleman.mdc",
    "gemini": "GEMINI.md",
    "copilot": ".github/copilot-instructions.md",
    "opencode": "AGENTS.md",
    "windsurf": ".windsurf/rules/hawkins.md",
    "mcp": None,
    "antigravity": "rules/AGENTS.md",
    "codex-marketplace": None,
}


def guide_bytes(target):
    path = GUIDES[target]
    return len(render_targets([target])[Path(path)].encode("utf-8")) if path else 0


if __name__ == "__main__":
    for target in SUPPORTED_TARGETS:
        print(f"{target:18} {guide_bytes(target):6}  {GUIDES[target] or '(no project guide)'}")

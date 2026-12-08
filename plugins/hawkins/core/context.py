"""Safe project-context resolution for local and external HAWKINS context."""
from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path

CONTEXT_ENV = "HAWKINS_CONTEXT_DIR"
CONTEXT_FILENAME = ".hawkins.md"


@dataclass(frozen=True)
class ContextResolution:
    path: Path | None
    source: str


def _redirected(path: Path) -> bool:
    return path.is_symlink() or getattr(path, "is_junction", lambda: False)()


def _safe_path(path: Path) -> Path:
    path = path.expanduser()
    for parent in (path, *path.parents):
        if _redirected(parent):
            raise ValueError(f"HAWKINS context path uses a symlink or junction: {path}")
    return path.resolve()


def configured_context_dir(project: Path, value: str | Path | None = None) -> Path | None:
    raw = value if value is not None else os.environ.get(CONTEXT_ENV)
    if raw is None or not str(raw).strip():
        return None
    candidate = Path(raw).expanduser()
    if not candidate.is_absolute():
        candidate = project / candidate
    return _safe_path(candidate)


def context_destination(project: Path, value: str | Path | None = None) -> Path | None:
    directory = configured_context_dir(project, value)
    if directory is None:
        return None
    identity = os.path.normcase(str(_safe_path(project)))
    project_key = hashlib.sha256(os.fsencode(identity)).hexdigest()
    return _safe_path(directory / project_key / CONTEXT_FILENAME)


def resolve_context(project: Path, value: str | Path | None = None) -> ContextResolution:
    """Find local/parent context first, then the explicit external fallback."""
    project = _safe_path(project)
    seen: set[Path] = set()
    current = project
    while current not in seen:
        seen.add(current)
        candidate = current / CONTEXT_FILENAME
        if candidate.is_file() and not _redirected(candidate):
            return ContextResolution(candidate, "project")
        parent = current.parent
        if parent == current:
            break
        current = parent

    fallback = context_destination(project, value)
    if fallback is not None and fallback.is_file() and not _redirected(fallback):
        return ContextResolution(fallback, "external")
    return ContextResolution(None, "missing")

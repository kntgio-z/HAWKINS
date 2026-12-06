"""Evidence capture for the trusted local workflow CLI."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess

from .redaction import sanitize


BOUNDARIES = ("unit", "http", "storage", "rendering", "process", "filesystem")
_SKIPPED = re.compile(
    r"\b(?:[1-9]\d*\s+(?:skipped|pending|todo)|(?:skipped|pending|todo)\s*[=:]\s*[1-9]\d*)\b",
    re.IGNORECASE,
)


def _snapshot(root: Path, files: list[str]) -> tuple[list[str], str]:
    root = root.resolve(strict=True)
    if not isinstance(files, list) or not files:
        raise ValueError("List the relevant source, test and configuration files.")
    snapshot = {}
    for name in files:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Evidence paths must be nonempty workspace-relative filenames.")
        relative = Path(name)
        path = root / relative
        if relative.anchor or ".." in relative.parts or not path.resolve().is_relative_to(root):
            raise ValueError("Evidence files must stay inside the workspace.")
        try:
            with path.open("rb") as stream:
                digest = hashlib.sha256()
                for chunk in iter(lambda: stream.read(65536), b""):
                    digest.update(chunk)
        except FileNotFoundError:
            snapshot[relative.as_posix()] = None
        else:
            snapshot[relative.as_posix()] = digest.hexdigest()
    encoded = json.dumps(snapshot, sort_keys=True, separators=(",", ":")).encode()
    return sorted(snapshot), hashlib.sha256(encoded).hexdigest()


def _valid_command(command: object) -> bool:
    return (isinstance(command, list) and bool(command)
            and all(isinstance(arg, str) and "\0" not in arg for arg in command)
            and bool(command[0].strip()))


def run_check(root: Path, command: list[str], files: list[str], *, boundary: str = "unit",
              skipped: bool = False, mocked_subject: bool = False, timeout: float = 120) -> dict:
    """Capture one command and fingerprint its declared inputs on both sides."""
    if not _valid_command(command) or boundary not in BOUNDARIES:
        raise ValueError("Supply an executable and a supported evidence boundary.")
    if type(skipped) is not bool or type(mocked_subject) is not bool:
        raise ValueError("Skip and mock review flags must be booleans.")
    before = _snapshot(root, files)
    try:
        result = subprocess.run(command, cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        raise TimeoutError("Verification timed out. Inspect side effects before an explicit retry.") from None
    output = result.stdout.decode("utf-8", errors="replace")
    after = _snapshot(root, files)
    safe_output = sanitize(output)
    summary = safe_output.strip() or "(no command output)"
    if len(summary) > 4096:
        summary = "[last 4096 characters]\n" + summary[-4096:]
    return sanitize({
        "kind": "command", "command": command, "files": before[0], "revision": before[1],
        "boundary": boundary, "exit_code": result.returncode, "summary": summary,
        "skipped": skipped or bool(_SKIPPED.search(output)), "mocked_subject": mocked_subject,
        "changed_during_check": before != after,
    })


def manual_evidence(summary: str) -> dict:
    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("Describe the observation.")
    return sanitize({"kind": "observation", "summary": summary})


def validate_evidence(root: Path, records: list[dict], required_boundaries: list[str]) -> None:
    """Recheck each command's declared inputs immediately before a verified handoff."""
    if not isinstance(records, list) or not isinstance(required_boundaries, list):
        raise ValueError("Evidence and required boundaries must be lists.")
    covered = set()
    for record in records:
        if not isinstance(record, dict) or not isinstance(record.get("summary"), str) or not record["summary"].strip():
            raise ValueError("Evidence requires an output summary.")
        if record.get("kind") == "observation":
            continue
        if record.get("kind") != "command" or not _valid_command(record.get("command")):
            raise ValueError("Evidence requires the exact verification command.")
        if type(record.get("exit_code")) is not int or record["exit_code"] != 0:
            raise ValueError("Verification failed or lacks a deterministic exit code.")
        if any(record.get(flag) is not False for flag in ("skipped", "mocked_subject")):
            raise ValueError("Review incomplete, assertions skipped, or system under test replaced.")
        files = record.get("files")
        if not isinstance(files, list) or not files or record.get("changed_during_check") is not False:
            raise ValueError("Missing or unstable verification inputs. Run verification again.")
        if _snapshot(root, files)[1] != record.get("revision"):
            raise ValueError("Evidence is stale. Run verification against the edited files.")
        if record.get("boundary") not in BOUNDARIES:
            raise ValueError("Unsupported verification boundary.")
        covered.add(record["boundary"])
    if not covered:
        raise ValueError("A verified claim requires fresh command evidence.")
    for boundary in required_boundaries:
        if boundary not in BOUNDARIES or boundary not in covered:
            raise ValueError(f"Missing required boundary evidence: {boundary}.")

"""Local, resumable workflow. Run from the project root with trusted commands only."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys

from core.capabilities import probe
from core.evidence import BOUNDARIES as CHECK_TYPES, manual_evidence, run_check, validate_evidence
from core.redaction import DiagnosticParser, RedactionError, sanitize

PHASES = ("Discover", "Plan", "Execute", "Verify", "Review", "Handoff")
OUTPUTS = dict(zip(PHASES, ("scope", "plan", "changes", "verification", "review", "handoff")))
BOUNDARIES = tuple(value for value in CHECK_TYPES if value != "unit")
LEDGER = "Skipped / Not Checked / Known Risks"
DB = ".hawkins-workflow.sqlite3"


def parser():
    cli = DiagnosticParser(description=__doc__)
    cli.add_argument("task", help="workspace-local task ID")
    actions = cli.add_subparsers(dest="action", required=True)
    start = actions.add_parser("start")
    start.add_argument("--host", default="universal")
    start.add_argument("--goal", required=True)
    actions.add_parser("status")
    advance = actions.add_parser("advance")
    advance.add_argument("phase", choices=PHASES, help="current phase to finish")
    advance.add_argument("output", help="result of this phase")
    advance.add_argument("--boundary", action="append", choices=BOUNDARIES, default=[])
    advance.add_argument("--no-boundary", metavar="RATIONALE")
    advance.add_argument("--gap", action="append", default=[])
    check = actions.add_parser("check")
    check.add_argument("--file", action="append", required=True, dest="files")
    check.add_argument("--boundary", default="unit", choices=("unit", *BOUNDARIES))
    check.add_argument("--skipped", action="store_true")
    check.add_argument("--mocked-subject", action="store_true")
    check.add_argument("--timeout", type=int, default=120)
    check.add_argument("command", nargs=argparse.REMAINDER)
    actions.add_parser("observe").add_argument("summary")
    fail = actions.add_parser("fail")
    fail.add_argument("kind", choices=("timeout", "hook", "gate"))
    fail.add_argument("reason")
    actions.add_parser("retry").add_argument("reconciliation", help="what was inspected or fixed")
    actions.add_parser("reverify")
    return cli


def block(state, kind, reason):
    failure = dict(step=state["phase"], kind=kind, reason=reason,
                   automatic_retry=False, recovery="Inspect the failure and any partial effects, then record retry with the reconciliation.")
    state["failures"].append(failure)
    state["blocked"] = failure


def advance(state, args, root):
    phase = state["phase"]
    if args.phase != phase or not args.output.strip():
        raise ValueError("Supply the current phase and its completed output.")
    if args.phase != "Plan" and (args.boundary or args.no_boundary):
        raise ValueError("Declare boundaries during Plan.")
    if phase == "Plan":
        if bool(args.boundary) == bool((args.no_boundary or "").strip()):
            raise ValueError("Declare required boundaries or give a no-boundary rationale.")
        state["boundaries"] = args.boundary
        if args.no_boundary:
            state[LEDGER].append("Boundary unverified: " + args.no_boundary)
    if phase in ("Verify", "Review", "Handoff"):
        validate_evidence(root, state["evidence"], state["boundaries"])
    state["outputs"][phase] = args.output
    state[LEDGER].extend(args.gap)
    index = PHASES.index(phase) + 1
    state["phase"] = PHASES[index] if index < len(PHASES) else "Complete"


def update(state, args, root):
    action = args.action
    if action == "retry":
        if not state["blocked"] or not args.reconciliation.strip():
            raise ValueError("Retry requires a blocked step and a reconciliation note.")
        state["failures"][-1]["reconciliation"] = args.reconciliation
        if state["phase"] == "Verify":
            state["previous_evidence"].extend(state["evidence"])
            state["evidence"].clear()
        state["blocked"] = None
        return
    if state["blocked"]:
        raise ValueError("Step blocked. Inspect status and reconcile before retry.")
    if action == "reverify" and state["phase"] in ("Review", "Handoff", "Complete"):
        state["phase"] = "Verify"
        state["previous_evidence"].extend(state["evidence"])
        state["evidence"].clear()
        for phase in PHASES[3:]:
            state["outputs"].pop(phase, None)
        return
    if state["phase"] == "Complete":
        raise ValueError("Task is complete. Use reverify after edits.")
    if action == "advance":
        advance(state, args, root)
    elif action == "fail":
        block(state, args.kind, args.reason)
    elif action == "observe":
        state["evidence"].append(manual_evidence(args.summary))
    elif action == "check" and state["phase"] == "Verify":
        command = args.command[1:] if args.command[:1] == ["--"] else args.command
        record = run_check(root, command, args.files, boundary=args.boundary,
                           skipped=args.skipped, mocked_subject=args.mocked_subject, timeout=args.timeout)
        # Compare sanitized identities because previously saved records are already redacted.
        record = sanitize(record)
        def identity(item):
            return item.get("command"), set(item.get("files", {})), item.get("boundary")
        state["evidence"] = [e for e in state["evidence"] if identity(e) != identity(record)]
        state["evidence"].append(record)
        validate_evidence(root, [record], [])
    else:
        raise ValueError("Action unavailable in the current phase.")


def execute(args, root):
    path = root / DB
    for candidate in (path, *(Path(str(path) + suffix) for suffix in ("-journal", "-wal", "-shm"))):
        if candidate.is_symlink() or (candidate.exists() and
                (not candidate.is_file() or candidate.stat().st_nlink > 1 or candidate.resolve() != candidate)):
            raise ValueError("Workflow storage must be an ordinary workspace file.")
    if args.action != "start" and not path.exists():
        raise ValueError("No recorded task in this workspace.")
    with closing(sqlite3.connect(path, isolation_level=None)) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("CREATE TABLE IF NOT EXISTS tasks (id TEXT PRIMARY KEY, state TEXT NOT NULL)")
        key = sanitize(args.task)
        if key != args.task or not key.strip():
            raise ValueError("Use a non-sensitive task identifier.")
        row = conn.execute("SELECT state FROM tasks WHERE id=?", (key,)).fetchone()
        if args.action == "start":
            if row:
                raise ValueError("Task already exists. Use status to resume.")
            state = dict(phase="Discover", goal=args.goal, outputs={}, evidence=[], previous_evidence=[], boundaries=[],
                         blocked=None, failures=[], registry=probe(root, args.host))
            state[LEDGER] = []
        elif row:
            state = json.loads(row[0])
        else:
            raise ValueError("Unknown task. Use start.")
        error = False
        if args.action == "status":
            if state["phase"] in ("Review", "Handoff", "Complete"):
                try:
                    validate_evidence(root, state["evidence"], state["boundaries"])
                except ValueError as exc:
                    state["phase"] = "Verify"
                    for phase in PHASES[3:]:
                        state["outputs"].pop(phase, None)
                    block(state, "gate", str(exc))
            error = bool(state["blocked"])
        elif args.action != "start":
            if args.action == "check" and state["phase"] == "Verify" and not state["blocked"]:
                # Leave a durable stop if the process dies after the command starts.
                block(state, "interrupted", "Verification started; its result has not been recorded.")
                pending = json.dumps(sanitize(state))
                conn.execute("UPDATE tasks SET state=? WHERE id=?", (pending, key))
                conn.commit()
                conn.execute("BEGIN IMMEDIATE")
                if conn.execute("SELECT state FROM tasks WHERE id=?", (key,)).fetchone()[0] != pending:
                    raise ValueError("Task changed before verification. Inspect status.")
                state["failures"].pop()
                state["blocked"] = None
            try:
                update(state, args, root)
            except RedactionError:
                raise
            except (ValueError, OSError, TimeoutError) as exc:
                if not state["blocked"] and state["phase"] != "Complete":
                    block(state, "timeout" if isinstance(exc, TimeoutError) else "gate", str(exc))
                else:
                    raise
                error = True
        state["required_output"] = OUTPUTS.get(state["phase"])
        safe = sanitize(state)
        conn.execute("INSERT OR REPLACE INTO tasks VALUES (?,?)", (key, json.dumps(safe)))
        if args.action != "start":
            safe["registry"].pop("notices", None)
        return safe, int(error or bool(state["blocked"]))


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        state, code = execute(args, Path.cwd().resolve())
        print(json.dumps(state, indent=2))
        return code
    except (ValueError, OSError, sqlite3.Error) as exc:
        try:
            print(sanitize(str(exc)), file=sys.stderr)
        except RedactionError:
            print("Redaction failed. Output withheld.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

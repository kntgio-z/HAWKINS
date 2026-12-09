# HAWKINS usage reference

For installation and a first task, start with the [README](../README.md). This guide covers prompt-routing previews, MCP configuration, optional task recording and companion reports. Everyday chat use needs no recorder commands.

## CLI and MCP usage

### CLI preview

With the standalone CLI installed, inspect how a prompt is classified and routed. These commands print a routing brief; they do not execute the task:

```sh
hawkins translate "The checkout button double-submits on mobile at 360px"
hawkins translate "Review my PR against main without editing files" --format json
```

### MCP server

With the standalone CLI installed, run these commands from your application repository:

```sh
hawkins --target mcp
hawkins --target mcp --apply
```

The first command previews; the second writes the local runtime and configuration example. Register `.hawkins/mcp_server.py` in your MCP client using `.hawkins/mcp-config.example.json`. The JSON below assumes the client starts in your project root; otherwise use an absolute script path. Set `command` to a Python 3.10+ executable available to that client (`python3`, for example):

The runtime includes `.hawkins/reference/setup.md`. Translating `$hawkins init` or `/hawkins init` returns that playbook alongside the routing result; translation itself does not write project context.

```json
{
  "mcpServers": {
    "hawkins-middleman": {
      "command": "python3",
      "args": [".hawkins/mcp_server.py", "--output-mode", "adaptive"]
    }
  }
}
```

Exposed tools:

- `translate_prompt` — classifies a plain-English prompt and generates a routing brief
- `get_specialist_profile` — loads a role by internal ID (`dustin`) or neutral alias (`backend`)
- `get_protocol_playbook` — returns the protocol summary, posture, default crew and deliverable by alias (`incident`, `root_cause`, `release_review`, `experiment`, `full_delivery`) or internal ID
- `de_theme_text` — replaces Hawkins references with plain engineering titles

## Routine work

For a routine documentation correction, one owner can fix the setup link, preserve unrelated text and verify the actual page and destination. No database task or phase commands are required. In a workspace containing `README.md` with `[Setup](SETUP.md)` and a `SETUP.md` file, run:

```sh
python -B -c "from pathlib import Path; assert '[Setup](SETUP.md)' in Path('README.md').read_text(encoding='utf-8'); assert Path('SETUP.md').is_file()"
```

After the check succeeds, the existing task/PR handoff states the outcome, protected behavior, owner/scope, changed paths, exact command and exit 0, reviewer (self-review if applicable) and remaining gaps. Unrun, failed, skipped or mocked checks cannot establish a verified claim. Authorization, accessibility and security checks still apply to relevant changes.

Use persistent recording for long-running or interrupted implementation, or an explicit traceability requirement. If a routine implementation is interrupted after writing a file, inspect partial effects before continuing. Start a recorder task with the existing scope and completed work, note the reconciliation, then run fresh checks on current files. If a record already exists, resume it with `status` instead of starting again.

## Recording real task outcomes

When evaluating the workflow, add observations to the existing task/PR handoff: task ID and scope, starting revision, chosen crew and effective host/model (unknown if unconfirmed), delivered outcome, who reviewed it, who accepted it and when, evidence paths, failures/rework, elapsed wall time, active effort and actual agent cost. Name each measurement's source and units. Use seconds for time and an explicit currency for cost; missing values are **unknown**, never zero. A command's duration is not the task's duration or active effort. Keep measured charges separate from pricing estimates. This is optional evaluation guidance, not a new requirement for every small edit.

Count a delivery as successful only after the human owner explicitly accepts it; a recorder's `Complete` phase or passing checks establish no human acceptance. Record rejected and pending outcomes too. Count documented revision events as rework, explaining the counting rule; test failures and reruns are separate observations. Preserve failures, exclusions and reviewer identity, and label self-review. Use `observe` on an active recorder task for manual context; it cannot replace verification commands. Add later acceptance to the existing handoff rather than rewriting a completed task's history. Redact sensitive usage data before sharing it.

## Resuming a task and recording evidence

After the [quick install](../README.md#quick-install) with the universal or MCP target, run the workflow CLI from the project root. With another target, substitute the absolute path to the checkout's `workflow.py`. The [architecture](../README.md#how-it-works) describes routing. The local CLI persists phase outputs, evidence, failures and the handoff ledger in `.hawkins-workflow.sqlite3`. Keep this file local. Instruction-only hosts use the same fields in a written handoff and disclose that persistence and automatic gates are unavailable; host permissions remain controlled by the active harness.

Try this in a disposable workspace containing the universal bundle and a `result.txt` file whose exact contents are the two bytes `42`. Each invocation resumes the same task. If Linux provides only `python3`, activate a Python virtual environment first, or use `python3` throughout, including after the check command's `--`.

```sh
python .hawkins/workflow.py sample start --goal "Verify the saved result" --host universal
python .hawkins/workflow.py sample advance Discover "The stored result should be 42"
python .hawkins/workflow.py sample advance Plan "Read the real file" --boundary filesystem
python .hawkins/workflow.py sample advance Execute "Prepared result.txt"
python .hawkins/workflow.py sample check --file result.txt --boundary filesystem -- python -c "from pathlib import Path; assert Path('result.txt').read_bytes() == b'42'"
python .hawkins/workflow.py sample advance Verify "The persisted bytes match"
python .hawkins/workflow.py sample advance Review "Reviewed the assertion and its inputs"
python .hawkins/workflow.py sample advance Handoff "Delivered the verified result"
python .hawkins/workflow.py sample status
```

An Evidence Block captured by that check is shown below. The revision fingerprints the contents and names of all declared files. Repeat `--file` for each relevant source, test and configuration file, including paths whose deletion matters. Use multiple checks for separate claims. Record a manual observation with `observe "description"`. Observations can add context but cannot satisfy verification.

```json
{
  "kind": "command",
  "command": ["python", "-c", "from pathlib import Path; assert Path('result.txt').read_bytes() == b'42'"],
  "files": ["result.txt"],
  "revision": "e2e96737a4126a80ba4661780a39f36d9e68fc0dbc242f7aa4be666e10cd64cb",
  "boundary": "filesystem",
  "exit_code": 0,
  "summary": "(no command output)",
  "skipped": false,
  "mocked_subject": false,
  "changed_during_check": false
}
```

An invalid claim such as `{"kind":"command","summary":"tests passed"}` lacks the command, exit code and fingerprint. A nonzero exit, stale inputs, declared mock of the subject or skipped assertions also block the gate. Review the actual assertions, command and file scope. Pass `--skipped` or `--mocked-subject` where applicable. The runner also recognizes common skip summaries. It cannot infer whether a command exercises the claimed behavior.

| Change | Evidence to plan |
| --- | --- |
| API or authorization | `http` against a local endpoint, including the denied case when relevant |
| Persistence or migration | `storage` against a disposable database |
| UI | `rendering` from an actual renderer |
| CLI or installation | `process` for the command or `filesystem` for its written output |
| No relevant or safe boundary | `--no-boundary "reason"` in Plan records the gap in the ledger |

Repeat `--boundary` in Plan for multiple required checks. Use the default `unit` label for isolated checks. A reviewer confirms that each labeled command actually crosses its stated boundary. Add unrun work with `--gap "description"` on a phase advance. Render the final **Skipped / Not Checked / Known Risks** section from the ledger, writing **None** for an empty list.

### Recovering from a blocked workflow

- Run `status` with the original task ID and working directory. A blocked task returns exit code 1 and records the step, original reason and recovery action. Status resumes without replaying commands.
- Record tool failures with `fail hook "reason"` or `fail timeout "reason"`. On a timeout or interruption, inspect partial writes and running child processes first. Reconcile the affected system and use `retry "what was inspected or fixed"` to unlock the step. In Verify this archives the old evidence and requires fresh checks. A retry never executes the original command.
- After editing reviewed files, use `reverify` from Review, Handoff or Complete and repeat Verify through Handoff. Status also checks freshness at those phases. A blocked state requires reconciliation first.
- For setup conflicts, preview again and compare the named files with the project's copies. Follow the [existing instruction file procedure](../README.md#existing-instruction-files). If a target rejects an entrypoint, confirm the target, working directory, installed files and Python executable against [CLI and MCP usage](#cli-and-mcp-usage). A host without shell access uses the written fallback above.
- At task start the CLI checks recognized companion metadata and stores a capability registry. Missing or unreadable metadata selects built-in checks. Set `HAWKINS_SKILLS_DIR` for a host-specific skills directory. A detected skill does not establish that its hooks actually ran.
- Credential-like fields and recognized token patterns are masked before workflow output or storage. Set `HAWKINS_REDACT_ENV` to comma- or space-separated names for additional sensitive environment values. Supply credentials through your environment. Shell history, child-created artifacts and files handled by the host have their own disclosure boundaries.

## Optional integrations

During Plan, `--work ui` or `--work code` declares baseline responsibilities. Select an optional host report separately with `--review ui`, `--review review` or, for a requested inventory, `--review debt`. Installed metadata never selects reports. The workflow records selected host findings, resolutions and availability gaps. See [recording companion reviews](companion-review.md).

Shared rules 1 and 2 work standalone and do not bundle or require external tools:

- **Code structure (Rule 1):** host-reported review and debt findings from [Ponytail](https://github.com/DietrichGebert/ponytail).
- **Frontend & UI quality (Rule 2):** host-reported UI findings from [Impeccable](https://github.com/pbakaus/impeccable).

The [companion specialization map](../AGENTS.md#companion-specializations) assigns these skills and commands to each role. Specialists read the installed playbook when its trigger matches their task; unavailable companions fall back to the shared rules with an explicit availability gap. Reviews remain read-only, and command selection does not authorize installation or unrelated changes.


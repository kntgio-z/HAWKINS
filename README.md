<div align="center">

<img src="assets/hawkins-logo.png" alt="HAWKINS logo" width="160">

# HAWKINS

[![Last Commit](https://img.shields.io/github/last-commit/kntgio-z/HAWKINS?style=flat-square&color=18181b&labelColor=09090b)](https://github.com/kntgio-z/HAWKINS/commits/main)
[![GitHub Stars](https://img.shields.io/github/stars/kntgio-z/HAWKINS?style=flat-square&color=18181b&labelColor=09090b)](https://github.com/kntgio-z/HAWKINS/stargazers)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-18181b?style=flat-square&logo=python&logoColor=white&labelColor=09090b)](#quick-install)

</div>

HAWKINS is a **SIMPLE ENGINEERING WORKFLOW** for coding agents. Start with one owner, a clear outcome and relevant checks; use specialist roles when the task needs them.

Keep development simple: reuse existing code and platform features, prefer the smallest complete change, and add abstractions, dependencies or mandatory steps only for a demonstrated user need. Preserve verification, recovery and human control. The [workflow tickets](docs/tickets/README.md) distinguish completed improvements from remaining work.

The shortest useful path is one owner, the requested change, relevant checks and a short handoff with honest review identity. Add specialists for defined deliverables: an API/UI/auth feature needs backend behavior, accessible UI, a trust-boundary review and regression verification; unrelated roles need no assignment. Work sequentially by default and isolate concurrent writers.

Optional `.hawkins/config.json` switches control workflow cases, companions and individual features. Integrations are enabled by default and selected by task need. Subagents inherit the current model; explicit task/subtask choices produce validated native host plans, with unsupported or unknown choices reported before delegation. See [configuration, coverage and model examples](skills/hawkins/reference/setup.md#optional-integrations-and-models). Settings authorize no extra actions and preserve baseline safeguards.

Current production assessment: **blocked pending release verification**. Routing and configuration-path fixes are implemented; see the [acceptance criteria and verification evidence](docs/production-readiness.md).

## Quick install

### Plugin with separate agent skills (Codex / Claude Code)

Install one HAWKINS plugin with a single front-door skill. Keep the checkout outside your application repository; run `$hawkins init` or `/hawkins init` to install project-scoped role agents for the harness you choose.

```sh
git clone https://github.com/kntgio-z/HAWKINS.git
codex plugin marketplace add ./HAWKINS
codex plugin add hawkins@hawkins
```

Reload Codex, then use `$hawkins <task>` for the workflow, or `$hawkins:nancy`, `$hawkins:dustin`, etc. Claude Code uses `/hawkins <task>` and `/hawkins:<agent>`. The harness controls picker labels and may display a namespaced workflow entry; select that entry if it does not recognize the short form. See [plugin setup](SETUP.md#plugin-installation).

For setup directly in your agent/harness chat, send `$hawkins init` (Codex) or `/hawkins init` (other agents). The agent asks whether setup belongs in the app or outside it, then uses the CLI or bundled runtime for equivalent setup.

Both marketplace catalogs install only `plugins/hawkins/`: the skill instructions, their references, plugin manifests, and the self-contained setup runtime. Application code, tests, benchmarks, and local files are excluded from this package.

The host manages the installed location/cache. Do not copy files into its cache manually. Plugin use does not require project initialization; the bundled setup runtime needs Python 3.10+ only when `$hawkins init` performs CLI-equivalent setup.

### Standalone CLI and project instructions

From the same checkout:

```sh
python -m pip install -e ./HAWKINS
```

On Windows, use `py -3` in place of `python`. The following options install standalone instructions, without registering plugin picker entries.

### For you, across projects

Install the skill in your user directory. This leaves application repositories unchanged:

```sh
hawkins --global --target codex
hawkins --global --target codex --apply
```

The first command previews; the second writes. Use `--target claude` or `--target codex,claude` for Claude Code or both tools. Global installation currently supports these two tools and includes the workflow instructions, without project guides, specialist profiles, or a local Python runtime.

Reload your coding tool, open a project, and invoke `$hawkins <task>` in Codex or `/hawkins <task>` in Claude Code. Project context is optional: send `$hawkins init` or `/hawkins init` in chat to save or refresh it.

### For a project and its team

Install project guides, specialist profiles, and the skill in one repository:

```sh
cd path/to/my-app
hawkins --init --target codex
```

Setup shows detected settings, asks up to four short questions, previews files, and asks to apply. It offers harness options with detected tools preselected, then asks about purpose/users, special constraints, and verification commands only when none were detected. Passing `--target` skips the harness question. Voice defaults to `adaptive`.

Commit the generated instructions and `.hawkins.md` to share them with teammates. Keep the workflow database local. Use `--roles-only` to preserve an existing root guide.

To keep context outside the repository, set `HAWKINS_CONTEXT_DIR` before setup. Each checkout gets its own file in that directory. If you use `hawkins --init --context-dir DIR` for a one-time setup, set `HAWKINS_CONTEXT_DIR` to the same directory in later sessions. Run `hawkins context` from the project root to print the active file’s path. A project or parent `.hawkins.md` takes precedence.

See [setup and troubleshooting](SETUP.md) for all targets, presets, updates, and installation without the CLI.

## Use it

Give HAWKINS an ordinary task; you do not need to learn the role names or protocols.

| Request | Result |
| --- | --- |
| `/hawkins fix stale search results` | Investigate, fix the owning code, and verify the regression |
| `/hawkins review my PR against main` | Read-only findings with locations and impact |
| `/hawkins plan CSV export` | Scope, boundaries, and acceptance examples |
| `/hawkins docs update local setup` | Update and check the relevant documentation |
| `/hawkins list agents` | List the lead and seven specialist roles |
| `/hawkins:nancy write a regression test` | Request the QA specialist directly |
| `/hawkins init` | Save or refresh optional project context |

Select an agent with `$hawkins:<agent> <task>` or `/hawkins:<agent> <task>`, for example `$hawkins:nancy test webhook retries`. Valid IDs: `hopper`, `dustin`, `max`, `nancy`, `robin`, `mike`, `eleven`, `steve`. Before project `init`, the plugin exposes only the front-door `hawkins` skill and routes these suffixes as prompt text; project `init` installs the `hopper` coordinator skill and seven specialist skills for each skill target, plus native agent profiles on supported hosts. The standalone skill follows the same shorthand behavior. With no trailing task, the selected role uses the current task.

Use `$hawkins` instead of `/hawkins` in Codex. `adaptive` voice uses plain engineering titles unless you use character names; `neutral` always uses plain titles, and `themed` allows concise character labels. Configure it with `--output-mode` during project installation.

Reviews, plans, and incident investigations stay read-only unless changes are separately authorized. Delegation depends on the host's available tools; hosts without subagents perform the same responsibilities sequentially.

## How it works

```mermaid
flowchart TB
    PROMPT["Plain-English Engineering Prompt"]
    MID["Step 0 · Translator (Middleman)<br/>core/translator.py · mcp_server.py"]
    LEAD["Lead & Integrator (hopper)<br/>Scope · Disjoint ownership · Verification"]

    subgraph RO["Read-Only Review"]
        direction LR
        MIKE["Product Spec<br/>mike"]
        ELEVEN["Security & Privacy<br/>eleven"]
    end

    subgraph IMPL["Implementation"]
        direction LR
        DUSTIN["Backend & Arch<br/>dustin"]
        MAX["Frontend & A11y<br/>max"]
    end

    subgraph VERIFY["Verification & Ops"]
        direction LR
        NANCY["QA & Debugging<br/>nancy"]
        STEVE["CI & Release<br/>steve"]
        ROBIN["Docs & DX<br/>robin"]
    end

    VOICE["Output Mirror<br/>adaptive | neutral | themed"]

    PROMPT --> MID --> LEAD
    LEAD --> RO
    LEAD --> IMPL
    LEAD --> VERIFY
    RO -.-> IMPL
    IMPL -.-> VERIFY
    VERIFY --> LEAD --> VOICE

    classDef accent fill:#7f1d1d,stroke:#b91c1c,stroke-width:1.5px,color:#f4f4f5
    classDef dark fill:#18181b,stroke:#52525b,stroke-width:1px,color:#f4f4f5
    classDef muted fill:#27272a,stroke:#52525b,stroke-width:1px,color:#e4e4e7

    class MID,LEAD accent
    class PROMPT,VOICE dark
    class MIKE,ELEVEN,DUSTIN,MAX,NANCY,STEVE,ROBIN muted
```

### Routing examples

Each internal protocol has a plain-English alias used by `adaptive`/`neutral` output and the MCP tools (`incident` = Code Red, `root_cause` = The Upside Down, `release_review` = The Gate, `experiment` = Hawkins Lab, `full_delivery` = The Party):

| Example prompt | Protocol alias | Assigned roles in order |
| --- | --- | --- |
| Live customers are seeing duplicate orders after deploy | `incident` | steve, nancy, eleven, dustin, robin |
| Investigate stale search results: the old response overwrites newer results | `root_cause` | nancy, dustin |
| Review my PR for layout regressions | `release_review` | eleven, nancy, dustin, max |
| Benchmark backend latency with synthetic data | `experiment` | dustin, nancy |
| Build a multi-tenant dashboard end-to-end | `full_delivery` | eleven, dustin, max, nancy |
| Add an end-to-end test for the API response parser | `focused_delivery` | nancy |

## Roles and neutral titles

| Internal ID | Character (internal) | Neutral title                     | Default access | Primary focus                                                      |
| ----------- | -------------------- | --------------------------------- | -------------- | ------------------------------------------------------------------ |
| `hopper`    | Jim Hopper           | Lead & Integrator                 | Coordinator    | Intent translation, scoping, delegation, integration, final proof  |
| `dustin`    | Dustin Henderson     | Backend & Architecture Engineer   | Read-write     | Business logic, APIs, data access, performance, refactoring        |
| `max`       | Max Mayfield         | Frontend & Accessibility Engineer | Read-write     | UI components, responsive layout, interaction states, a11y         |
| `nancy`     | Nancy Wheeler        | QA & Debugging Investigator       | Read-write     | Minimal repros, root-cause tracing, deterministic regression tests |
| `robin`     | Robin Buckley        | Documentation & DX Curator        | Read-write     | READMEs, onboarding, API references, runbooks, release notes       |
| `mike`      | Mike Wheeler         | Product & Requirements Planner    | Read-only      | User journeys, scope boundaries, acceptance criteria               |
| `eleven`    | Eleven               | Security & Privacy Reviewer       | Read-only      | AuthZ, tenant isolation, PII/log exposure, trust boundaries        |
| `steve`     | Steve Harrington     | CI & Release Reliability Engineer | Read-write     | Pipelines, build drift, rollout health, incident recovery          |

## Supported targets

```mermaid
flowchart LR
    SRC["Canonical Source<br/>AGENTS.md<br/>core/schema.py<br/>core/translator.py"]
    BUILD["setup_plugin.py<br/>core/adapters.py"]

    MD["Project Guides<br/>universal · windsurf"]
    AGENTS["Generated Agent Profiles<br/>codex · claude · cursor · gemini · copilot · opencode · antigravity"]
    MCP["MCP Stdio Server<br/>mcp (.hawkins/mcp_server.py)"]

    SRC --> BUILD
    BUILD --> MD
    BUILD --> AGENTS
    BUILD --> MCP

    classDef accent fill:#7f1d1d,stroke:#b91c1c,stroke-width:1.5px,color:#f4f4f5
    classDef dark fill:#18181b,stroke:#52525b,stroke-width:1px,color:#f4f4f5
    classDef muted fill:#27272a,stroke:#52525b,stroke-width:1px,color:#e4e4e7

    class BUILD accent
    class SRC dark
    class MD,AGENTS,MCP muted
```

| Target              | Main generated files                                                                                               |
| ------------------- | ------------------------------------------------------------------------------------------------------------- |
| `universal`         | `AGENTS.md`, `.hawkins/workflow.json`, `.agents/skills/hawkins/*`                                               |
| `codex`             | `AGENTS.md`, `.codex/agents/*.toml`, `.agents/skills/hawkins/*`                                                 |
| `claude`            | `CLAUDE.md`, `.claude/agents/*.md`, `.claude/skills/hawkins-middleman/SKILL.md`, `.claude/skills/hawkins/*`     |
| `cursor`            | `.cursor/rules/hawkins-middleman.mdc`, `.cursor/rules/hawkins-specialists.mdc`, `.cursor/agents/*.md`, `.cursor/skills/hawkins/*` |
| `gemini`            | `GEMINI.md`, `.gemini/agents/*.md`, `.gemini/skills/hawkins/*`                                                  |
| `copilot`           | `.github/copilot-instructions.md`, `.github/agents/*.agent.md`, `.github/skills/hawkins/*`                      |
| `opencode`          | `AGENTS.md`, `.opencode/agents/*.md`, `.opencode/skills/hawkins/*`                                              |
| `windsurf`          | `.windsurf/rules/hawkins.md`, `.windsurf/skills/hawkins/*`                                                      |
| `mcp`               | `.hawkins/mcp_server.py`, `.hawkins/mcp-config.example.json`                                                  |
| `antigravity`       | `.agents/agents/*.md`, `.agents/rules/AGENTS.md`, `.agents/skills/*/SKILL.md` |

The [context measurements](docs/context-size.md) list guide sizes and explain how each adapter makes the full specialist instructions available.

## Existing instruction files

The installer preserves matching files and reports conflicts before writing. Use `--roles-only` to keep an existing project guide, then merge any desired HAWKINS guidance manually. It does not resolve conflicts in other generated files. See [SETUP.md](SETUP.md) for refresh and legacy upgrade commands.

## CLI and MCP usage

### CLI preview

Inspect how a plain-English prompt is classified and routed:

```sh
python3 -m core.translator "The checkout button double-submits on mobile at 360px"
python3 -m core.translator "Review my PR against main without editing files" --format json
```

### MCP server

Install with `--target mcp --apply`, then register `.hawkins/mcp_server.py` in your MCP client (see `.hawkins/mcp-config.example.json`):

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

The [repository-task comparison plan](benchmarks/README.md#repository-task-comparison-wf-006) defines the agreed baseline and decision rule. The [current observations](benchmarks/results/v1.0.0.md#repository-task-observations-wf-006) are real work awaiting human acceptance, with unknown effort/cost. They are excluded from the separate PulseLedger scoreboard and establish no productivity gain.

## Resuming a task and recording evidence

After the [quick install](#quick-install) with the universal or MCP target, run the workflow CLI from the project root. With another target, substitute the absolute path to the checkout's `workflow.py`. The [architecture](#how-it-works) describes routing. The local CLI persists phase outputs, evidence, failures and the handoff ledger in `.hawkins-workflow.sqlite3`. Keep this file local. Instruction-only hosts use the same fields in a written handoff and disclose that persistence and automatic gates are unavailable; host permissions remain controlled by the active harness.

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
- For setup conflicts, preview again and compare the named files with the project's copies. Follow the [existing instruction file procedure](#existing-instruction-files). If a target rejects an entrypoint, confirm the target, working directory, installed files and Python executable against [CLI and MCP usage](#cli-and-mcp-usage). A host without shell access uses the written fallback above.
- At task start the CLI checks recognized companion metadata and stores a capability registry. Missing or unreadable metadata selects built-in checks. Set `HAWKINS_SKILLS_DIR` for a host-specific skills directory. A detected skill does not establish that its hooks actually ran.
- Credential-like fields and recognized token patterns are masked before workflow output or storage. Set `HAWKINS_REDACT_ENV` to comma- or space-separated names for additional sensitive environment values. Supply credentials through your environment. Shell history, child-created artifacts and files handled by the host have their own disclosure boundaries.

## Optional integrations

During Plan, `--work ui` or `--work code` declares baseline responsibilities. Select an optional host report separately with `--review ui`, `--review review` or, for a requested inventory, `--review debt`. Installed metadata never selects reports. The workflow records selected host findings, resolutions and availability gaps. See [recording companion reviews](docs/companion-review.md).

Shared rules 1 and 2 work standalone and do not bundle or require external tools:

- **Code structure (Rule 1):** host-reported review and debt findings from [Ponytail](https://github.com/DietrichGebert/ponytail).
- **Frontend & UI quality (Rule 2):** host-reported UI findings from [Impeccable](https://github.com/pbakaus/impeccable).

The [companion specialization map](AGENTS.md#companion-specializations) assigns these skills and commands to each role. Specialists read the installed playbook when its trigger matches their task; unavailable companions fall back to the shared rules with an explicit availability gap. Reviews remain read-only, and command selection does not authorize installation or unrelated changes.

## Verification

Run the offline Python suite from the checkout. Installer and workflow tests use temporary projects. The [PulseLedger protocol](benchmarks/README.md) describes the separate controlled benchmark and its additional prerequisites.

```sh
python3 -m unittest discover -s tests -v
```

---

<div align="center">

```text
───────────────────────  (( ◉ ))  OVER AND OUT  ───────────────────────
```

</div>

<div align="center">

<img src="assets/hawkins-logo.png" alt="HAWKINS logo" width="160">

# HAWKINS

[![Last Commit](https://img.shields.io/github/last-commit/kntgio-z/HAWKINS?style=flat-square&color=18181b&labelColor=09090b)](https://github.com/kntgio-z/HAWKINS/commits/main)
[![GitHub Stars](https://img.shields.io/github/stars/kntgio-z/HAWKINS?style=flat-square&color=18181b&labelColor=09090b)](https://github.com/kntgio-z/HAWKINS/stargazers)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-18181b?style=flat-square&logo=python&logoColor=white&labelColor=09090b)](#quick-install)

</div>

An eight-role engineering workflow for coding agents.

## Using HAWKINS (3 steps)

Before setup, a project does not have `/hawkins` yet. Install the `hawkins` CLI once, initialize your project with `hawkins --init`, and then call `/hawkins` in future sessions.

### 1. Install the `hawkins` CLI once

```sh
git clone https://github.com/kntgio-z/HAWKINS.git
pip install -e ./HAWKINS
```

*(Windows PowerShell: `py -3 -m pip install -e .\HAWKINS`.)*

### 2. Initialize your project (`hawkins --init`)

```sh
cd ~/projects/my-app
hawkins --init
```

`hawkins --init` scans your repo read-only, runs a short Q&A, shows the files it will create, and asks to apply them:

- **`.hawkins.md`** — saves your answers (harnesses, voice mode, invariants, test commands, protected paths). **Commit this file** so teammates and future sessions share the context.
- **Harness guide & profiles** — e.g. `AGENTS.md`, `CLAUDE.md`, `.codex/agents/*.toml`, `.claude/agents/*.md`.
- **`hawkins` skill (`SKILL.md`)** — installs `/hawkins` (or `$hawkins`) into your AI tool.

*(No CLI install? Run `python3 setup_plugin.py ~/projects/my-app --init --apply` from this repo, or tell your agent to follow [SETUP.md](SETUP.md).)*

### 3. Future sessions — just call `/hawkins`

Once `.hawkins.md` and the skill are installed, you never repeat setup. Inside your AI coding tool, call `/hawkins` (or `$hawkins`):

- `/hawkins Fix the stale search results bug` — reads `.hawkins.md`, picks the right roles, fixes it, and runs your saved test command.
- `/hawkins review` — runs a read-only release and security review against your invariants.
- `/hawkins:nancy write a regression test for webhook retries` — sends the task directly to QA (`nancy`).
- `/hawkins init` — refreshes `.hawkins.md` via Q&A if your stack, commands, or rules change.

## Keywords & flags at a glance

### Chat keywords (after `/hawkins`)

Every chat keyword calls **Jim Hopper (`hopper`)** or the matching Stranger Things character(s) below. In `adaptive` voice mode *(default)*, those characters run internally and replies use plain engineering titles unless you mention a character name (e.g. `/hawkins:nancy` or `ask Dustin`).

| Keyword | ST character(s) called | Protocol & what it does | Edits files? |
| --- | --- | --- | --- |
| `<plain English>` | **Jim Hopper (`hopper`)** → smallest matching crew | **Step 0 (Middleman)** auto-picks the right characters for your task | Depends on task |
| `build` / `feature` | **Mike (`mike`)** → **Dustin (`dustin`)** + **Max (`max`)** → **Nancy (`nancy`)** *(all 7 via **Hopper** for cross-cutting)* | **The Party** / focused feature delivery | Yes |
| `debug` / `fix` | **Nancy (`nancy`)** → **Dustin (`dustin`)** / **Max (`max`)** → **Nancy (`nancy`)** | **The Upside Down**: reproduce first, minimal fix, regression test | Yes |
| `review` / `audit` | **Hopper (`hopper`)** + **Eleven (`eleven`)**, **Nancy (`nancy`)**, **Dustin (`dustin`)**, **Max (`max`)** | **The Gate**: PR quality, regression, and security check | No (read-only) |
| `plan` / `spec` | **Mike (`mike`)** → **Hopper (`hopper`)** + **Nancy (`nancy`)** | Requirements, user journeys, boundaries, and acceptance criteria | No (read-only) |
| `incident` | **Steve (`steve`)**, **Nancy (`nancy`)**, **Eleven (`eleven`)**, **Dustin (`dustin`)**, **Max (`max`)**, **Robin (`robin`)** | **Code Red**: live outage triage and reversible containment | No (read-only) |
| `experiment` / `spike` | **Dustin (`dustin`)** / **Max (`max`)** + **Nancy (`nancy`)** | **Hawkins Lab**: isolated prototype or benchmark vs. baseline | Isolated only |
| `security` | **Eleven (`eleven`)** → **Dustin (`dustin`)** / **Max (`max`)** → **Nancy (`nancy`)** | Access control, tenant isolation, and secret/log leak review | Audit: No; fix: Yes |
| `docs` | **Robin (`robin`)** | README, onboarding, API docs, runbooks, and release notes | Docs only |
| `ci` / `release` | **Steve (`steve`)** (+ **Dustin (`dustin`)** on app errors) | CI failure diagnosis, build drift, and release readiness | CI/release only |
| `init` / `setup` / `teach` | **Hopper (`hopper`)** + **Robin (`robin`)** | Run or update `.hawkins.md` via Q&A | `.hawkins.md` |
| `doctor` | **Steve (`steve`)** / **Hopper (`hopper`)** | Check installed files, Python, Git state, and companion metadata | No (read-only) |
| `list agents` | **Hopper (`hopper`)** | List all 8 characters and roles without starting work | No |
| `:<role>` / `use <role>` | Named character (`hopper`, `dustin`, `max`, `nancy`, `robin`, `mike`, `eleven`, `steve`) | Calls that character directly for the task | Role-dependent |

### Sample chats

**1. Plain-English bug (`adaptive` keeps ST names internal)**

> **You:** `/hawkins debug typing "cat" then "cats" shows stale search results`  
> **Called behind the scenes:** **Hopper** opens **The Upside Down** → **Nancy** reproduces the race → **Dustin** fixes response ordering → **Nancy** adds a regression test.  
> **Agent reply:** Reports the root cause, changed files, and passing test using neutral engineering titles (`QA & Debugging`, `Backend`).

**2. Calling an ST character directly (`:<role>` or by name)**

> **You:** `/hawkins:eleven audit CSV export for revoked guests, and have Nancy write the negative test`  
> **Called:** **Eleven** (Security, read-only check) → **Nancy** (QA negative test case).  
> **Agent reply:** Uses concise character labels (`Eleven`, `Nancy`) without roleplay because you named them.

**3. Pre-merge review (`review` → The Gate)**

> **You:** `/hawkins review my PR against main`  
> **Called:** **Hopper** opens **The Gate** (read-only) with **Eleven**, **Nancy**, **Dustin**, and **Max**.  
> **Agent reply:** Lists ranked findings (security, regressions, UI/a11y) with file/line and smallest fix—no files modified.

**4. Live production outage (`incident` → Code Red)**

> **You:** `/hawkins incident customers see duplicate charges after today's deploy`  
> **Called:** **Hopper** triggers **Code Red** (read-only containment) — **Steve** checks deploy health, **Nancy** checks event timelines, **Eleven** checks exposure, **Dustin** isolates idempotency, **Robin** logs the timeline.  
> **Agent reply:** Gives known impact, reversible containment options, recovery signals, and rollback triggers without touching production.

**5. Quick specialist tasks (`docs`, `plan`, `experiment`)**

> **You:** `/hawkins docs update local setup for Windows` → calls **Robin** to rewrite and verify onboarding steps.  
> **You:** `/hawkins plan adding CSV export to billing reports` → calls **Mike** (read-only) to define scope, permissions, and acceptance criteria.  
> **You:** `/hawkins experiment virtualized table vs current on 5,000 rows` → calls **Dustin** + **Nancy** in **Hawkins Lab** to benchmark without touching production.

### Voice mode keywords (`--output-mode`)

- **`adaptive` *(default)*** — Uses plain engineering titles (`Backend`, `QA & Debugging`, `Security`) unless *you* use Hawkins names (`Dustin`, `The Upside Down`), in which case it mirrors them without roleplay.
- **`neutral`** — Always uses plain engineering titles, even if you mention Hawkins names.
- **`themed`** — Allows concise Hawkins labels (`Dustin`, `The Gate`) in replies, still with zero roleplay.

### CLI flags (`hawkins` and `setup_plugin.py`)

| Flag | Meaning |
| --- | --- |
| `--init` | Scan repo, run setup Q&A, and generate `.hawkins.md` + harness files |
| `--yes` | Accept detected Q&A defaults without prompting (requires `--init`) |
| `--refresh` | Update `.hawkins.md` and unmodified HAWKINS files, backing up old copies (requires `--init`) |
| `--dry-run` | Preview `hawkins --init` without writing (`setup_plugin.py` previews by default unless `--apply` is passed) |
| `--apply` | Write files when calling `setup_plugin.py` directly |
| `--roles-only` | Keep your existing `AGENTS.md` / `CLAUDE.md` while installing specialist profiles, `/hawkins`, and `.hawkins.md` |
| `--target <list>` | Select harnesses (`universal`, `codex`, `claude`, `cursor`, `gemini`, `copilot`, `opencode`, `windsurf`, `mcp`, `antigravity`, `all`) |
| `--doctor` | Run read-only setup diagnostics (Git state, Python version, adapter validation, companion metadata) |
| `--upgrade` | Back up and replace an untouched legacy HAWKINS / Storyboard Crew install |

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
| Build a multi-tenant dashboard end-to-end | `full_delivery` | mike, eleven, dustin, max, nancy, steve, robin |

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
| `antigravity`       | `agents/*.md`, `rules/AGENTS.md`, `.agent/skills/hawkins/*`                                                     |

The [context measurements](docs/context-size.md) list guide sizes and explain how each adapter makes the full specialist instructions available.

## Quick install

Requires Python 3.10+ and uses the standard library.

### Recommended · `hawkins --init` CLI Q&A setup (`.hawkins.md` + `/hawkins`)

1. **Install the `hawkins` bin once** from your cloned checkout:
   ```sh
   pip install -e ./HAWKINS
   ```
2. **Initialize any project:**
   ```sh
   cd ~/projects/my-app

   # Interactive Q&A setup (scans repo, asks questions, confirms, writes .hawkins.md + skill)
   hawkins --init

   # Quick non-interactive setup accepting detected defaults
   hawkins --init --yes

   # Update an existing .hawkins.md later (backs up the previous copy)
   hawkins --init --refresh

   # Preview only without writing files
   hawkins --init --dry-run
   ```

Or run `python3 setup_plugin.py ~/projects/my-app --init --apply` directly from the checkout without installing, or follow [SETUP.md](SETUP.md). If your repo already has a custom `AGENTS.md` / `CLAUDE.md`, combine `--init` with `--roles-only` to keep your guide while still installing `.hawkins.md`, specialist profiles, and the `hawkins` skill.

### Direct target install (without Q&A)

```sh
# Universal (AGENTS.md + manifest + hawkins skill)
python3 setup_plugin.py ~/projects/my-app --apply

# Claude Code
python3 setup_plugin.py ~/projects/my-app --target claude --apply

# Codex CLI
python3 setup_plugin.py ~/projects/my-app --target codex --apply

# Multiple harnesses at once
python3 setup_plugin.py ~/projects/my-app --target codex,claude,cursor,mcp --apply

# Request neutral voice for configurable guides and specialist profiles
python3 setup_plugin.py ~/projects/my-app --target all --output-mode neutral --apply
```

On Windows PowerShell, substitute `py -3` for `python3`.

The standalone Antigravity lead profile uses the canonical lead instructions.

### Setup health check

Run `python -B setup_plugin.py . --doctor --target codex` from the checkout, substituting the project directory for `.` when checking another workspace. The command reports Git working-tree state, Python version, adapter validation, discoverable host version and companion metadata. It leaves project files alone. Use `--target all` to inspect every supported adapter.

Exit code 1 indicates a failed check. An unavailable optional check is reported separately. Host version detection reads recognized npm package metadata. For desktop or standalone installs, check the version in the host. The repository declares no per-host minimum version, so adapter validation alone cannot establish live client compatibility.

### Codex wrapper and upgrades

`setup_hawkins.py` defaults to the Codex target. Use `--upgrade` for a recognized legacy installation with all original files intact. The preview checks their hashes. Applying the upgrade backs up those files beside the project directory.

```sh
python3 setup_hawkins.py ~/projects/my-app --upgrade
python3 setup_hawkins.py ~/projects/my-app --upgrade --apply
```

### Existing instruction files

The installer compares the files selected by the target. It preserves matching files and reports conflicts before writing. To keep an existing project guide, merge the instructions you need and run the same target with `--roles-only --apply`. Review any remaining conflicts in the other generated files.

## CLI and MCP usage

### CLI preview

Inspect how a plain-English prompt is classified and routed:

```sh
python3 -m core.translator "The checkout button double-submits on mobile at 360px"
python3 -m core.translator "Review my PR against main without editing files" --format json
```

### MCP server

Install with `--target mcp --apply`, then register `.hawkins/mcp_server.py` in your MCP client (see `.hawkins/mcp-config.example.json`):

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

## Resuming a task and recording evidence

After the [quick install](#quick-install) with the universal or MCP target, run the workflow CLI from the project root. With another target, substitute the absolute path to the checkout's `workflow.py`. The [architecture](#how-it-works) describes routing. The local CLI persists phase outputs, evidence, failures and the handoff ledger in `.hawkins-workflow.sqlite3`. Keep this file local. Instruction-only hosts use the same fields in a written handoff and disclose that persistence and automatic gates are unavailable. See [generated host controls](production-readiness/host-controls.md).

Try this in a disposable workspace containing the universal bundle and a `result.txt` file whose exact contents are the two bytes `42`. Each invocation resumes the same task.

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

During Plan, use `--work ui` or `--work code` to request the relevant companion checks. The workflow records host-reported findings, resolutions and availability gaps. See [recording companion reviews](docs/companion-review.md).

Shared rules 1 and 2 work standalone and do not bundle or require external tools:

- **Code structure (Rule 1):** host-reported review and debt findings from [Ponytail](https://github.com/DietrichGebert/ponytail).
- **Frontend & UI quality (Rule 2):** host-reported UI findings from [Impeccable](https://github.com/pbakaus/impeccable).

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

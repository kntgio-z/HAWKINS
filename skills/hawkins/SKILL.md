---
name: hawkins
description: "Run the HAWKINS engineering workflow for /hawkins, $hawkins, /hawkins:<agent>, and $hawkins:<agent> requests. Loads optional project context and routes implementation, debugging, reviews, and documentation to the relevant engineering roles."
argument-hint: "[init|setup|teach · build|debug|review|plan|incident|experiment|security|docs|ci · doctor|list agents|:<role>] [task]"
---

# HAWKINS

Use `$hawkins` / `/hawkins` for the main workflow, including `$hawkins init` / `/hawkins init` for optional setup directly in the agent or harness chat. A host may display the plugin entry with a namespace; treat that entry as the same base workflow, not as an agent ID.

Use this skill whenever the user invokes `/hawkins`, `$hawkins`, `/hawkins:<agent>`, `$hawkins:<agent>`, or asks to run the HAWKINS engineering workflow. The installed plugin intentionally exposes only this front-door skill; role skills and harness-native agents are project-scoped outputs created after `init`.

## 1. Load context; setup is optional

Read the project instructions, then run `hawkins context` from the project root (or `python -B <skill>/runtime/hawkins_cli.py context` in the plugin). Read the returned path. A missing context is normal before init. Project or parent context takes precedence over the project-specific entry in `HAWKINS_CONTEXT_DIR`. Read `reference/AGENTS.md` when installed, or the plugin root's `AGENTS.md`.

A missing `.hawkins.md` is not a setup gate. Inspect the repository and proceed with the task using the installed voice policy (default `adaptive`). Ask only if missing information materially affects that task. Do not create project configuration or install profiles merely because this skill is installed globally. `HAWKINS_CONTEXT_DIR` is an optional external context directory; it is never a reason to copy context into the project.

Read the project's optional `.hawkins/config.json` before routing optional work; absence means enabled defaults. Apply global, case, companion and feature opt-outs before selecting actions. Use the existing router when available, otherwise follow [configuration and model resolution](reference/setup.md#optional-integrations-and-models) directly. These settings never remove baseline validation, authorization, accessibility, fresh evidence or unresolved blockers. Report disabled and unavailable actions honestly; enabled never means executed or authorized. Do not create settings as a side effect of an ordinary task.

For an explicit `$hawkins init`, `/hawkins init`, `setup`, or `teach` request, read [reference/setup.md](reference/setup.md), ask whether setup belongs in the current app/project or outside it as a user-level install, run the same four-question Q&A in the invoking harness's native chat interface when available, and delegate the selected scope and completed answers to the existing CLI/setup engine. Do not manually emulate CLI writes in the prompt or silently skip an unanswered setup question. `list agents` and `doctor` do not require setup.

### Delegation

The main session acts as `hopper` and owns integration. Handle trivial work directly. For other tasks, delegate each scoped assignment directly to the matching specialist when the host permits delegation. If only generic workers are available, give each worker its role instructions, path ownership, restrictions, and acceptance checks. Specialists return evidence to the main session and never spawn agents. When delegation is unavailable or disallowed, perform the assignments sequentially and identify any self-review. An explicit specialist request goes directly to that role.

Subagents inherit the active parent's model by default: omit a native model parameter. A task choice passes to its subtasks, and a subtask choice overrides only that assignment. Validate an explicit choice against host-reported availability and use only that host's native parameter. Unknown availability or unsupported switching stops the affected delegation until validated or the user clears the override to elect inheritance. Never switch the lead session, silently substitute a model, or report planned parameters as execution. See the same configuration reference for clearing overrides and CLI/MCP examples.

## 2. Subcommands and Routing

Respect the `Output voice` configured in `.hawkins.md` (default `adaptive`: keep Hawkins character and protocol names strictly internal unless the user used them in the current prompt; `neutral`: never expose Hawkins names; `themed`: concise coordination labels permitted without roleplay).

### Agent shorthands

Parse an explicit role suffix before automatic task routing. Both `$hawkins:<agent> <task>` and `/hawkins:<agent> <task>` select the named role. Accept uppercase/lowercase names and the spaced forms `$hawkins :<agent>` and `/hawkins :<agent>` too. After project `init`, the selected harness receives role-specific agent profiles. Before `init`, use the front-door skill and its text shorthands; role entries are not auto-installed by the plugin.

| Agent ID | Responsibility |
| --- | --- |
| `hopper` | Lead and integration |
| `dustin` | Backend and architecture |
| `max` | Frontend and accessibility |
| `nancy` | QA and debugging |
| `robin` | Documentation |
| `mike` | Product requirements |
| `eleven` | Security and privacy |
| `steve` | CI and release |

For example, `$hawkins:nancy test webhook retries` and `/hawkins:nancy test webhook retries` both request QA. An explicit role takes precedence over inferred domain routing; keep the task's read-only restrictions and that role's permissions. `hopper` requests the lead. A specialist follows its role and shared rules without spawning further agents; if the host lacks that agent, perform the role in the current session and say so.

A shorthand without trailing text applies to the active task. If there is no active task, ask what the selected role should do. For an unknown ID, ask for a valid role instead of silently choosing one. If a host's command picker does not recognize an attached suffix, select the base `hawkins` skill and pass `:<agent> <task>` as its arguments.

Dispatch the remaining request after the invocation (or the active task if invoked bare):

- **`init` | `setup` | `teach`** — **Hopper (`hopper`)** + **Robin (`robin`)** save or refresh optional `.hawkins.md` via `reference/setup.md`.
- **`list agents`** — **Hopper (`hopper`)** returns the 8-character lineup (`hopper`, `dustin`, `max`, `nancy`, `robin`, `mike`, `eleven`, `steve`) without starting work, honoring the output voice policy.
- **`doctor`** — **Steve (`steve`)** / **Hopper (`hopper`)** runs read-only setup diagnostics (`python -B setup_plugin.py . --doctor` if available, or verifies `.hawkins.md` and installed harness files).
- **`:<role>` or `use <role>`** — Calls the named ST character directly (`hopper`, `dustin`, `max`, `nancy`, `robin`, `mike`, `eleven`, `steve`). Ask for clarification if the role ID is unknown.
- **Action keywords or any plain-English task** (each routes to its ST character crew and protocol; apply the `.hawkins.md` output voice policy in replies) —
  - `build` / `feature` → one owner first; **Mike (`mike`)** for ambiguous scope, **Dustin (`dustin`)** for backend, **Max (`max`)** for UI, and **Nancy (`nancy`)** for concrete verification work. Cross-cutting work selects only needed roles via **Hopper**; tests-only or docs-only scope wins over broad keywords.
  - `debug` / `fix` → **The Upside Down**: **Nancy (`nancy`)** reproduces & traces → **Dustin (`dustin`)** / **Max (`max`)** fixes → **Nancy (`nancy`)** verifies
  - `review` / `audit` → **The Gate** (read-only): **Hopper (`hopper`)** + **Eleven (`eleven`)**, **Nancy (`nancy`)**, **Dustin (`dustin`)**, **Max (`max`)**
  - `plan` / `spec` → **Mike (`mike`)** (read-only requirements, journeys & acceptance criteria) → hand off to **Hopper** & **Nancy**
  - `incident` → **Code Red** (read-only containment): **Steve (`steve`)**, **Nancy (`nancy`)**, **Eleven (`eleven`)**, **Dustin (`dustin`)**, **Max (`max`)**, **Robin (`robin`)**
  - `experiment` / `spike` → **Hawkins Lab** (isolated): **Dustin (`dustin`)** / **Max (`max`)** + **Nancy (`nancy`)**
  - `security` → **Eleven (`eleven`)** traces trust boundaries & leaks → **Dustin (`dustin`)** / **Max (`max`)** fixes if requested → **Nancy (`nancy`)** negative tests
  - `docs` → **Robin (`robin`)** updates & verifies READMEs, API docs, onboarding, and runbooks
  - `ci` / `release` → **Steve (`steve`)** diagnoses CI/build drift or release readiness (+ **Dustin (`dustin`)** for app errors)
  - Any ordinary prompt → **Hopper (`hopper`)** classifies via `.hawkins/mcp_server.py` / `core/translator.py` (when installed) or the Step 0 middleman rules in the project guide (`AGENTS.md` / `CLAUDE.md` / `GEMINI.md` / etc.) and calls the smallest matching character crew.

## 3. Execution Guardrails

1. Honor all **Critical invariants** and **Protected boundaries** in `.hawkins.md` when present.
2. Choose the smallest effective crew; handle trivial single-file edits directly without over-orchestrating.
3. Keep read-only postures strictly read-only (`review`, `plan`, `incident`, `security` audit).
4. Run the **Verification commands** recorded in `.hawkins.md` or discovered in the repository (narrowest meaningful check first, then impacted integration/build checks) after your final edit. Routine work uses a short task/PR handoff with outcome, protected behavior, scope/owner, paths, commands/results, reviewer and gaps. Use `.hawkins/workflow.py` for interrupted, long-running or explicitly traceable work; preserve ordered phases, fresh evidence and retry reconciliation when recording. Select optional companion reports by task need, never metadata alone; debt inventories are request-driven.
5. End with actual outcomes, changed/inspected paths, and any **Skipped / Not Checked / Known Risks**.

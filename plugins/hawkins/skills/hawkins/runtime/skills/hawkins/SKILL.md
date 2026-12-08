---
name: hawkins
description: "Run the HAWKINS engineering workflow for /hawkins, $hawkins, /hawkins:<agent>, and $hawkins:<agent> requests. Loads optional project context and routes implementation, debugging, reviews, and documentation to the relevant engineering roles."
argument-hint: "[init|setup|teach · build|debug|review|plan|incident|experiment|security|docs|ci · doctor|list agents|:<role>] [task]"
---

# HAWKINS

Use `$hawkins` / `/hawkins` for the main workflow, including `$hawkins init` / `/hawkins init` for optional setup directly in the agent or harness chat. A host may display the plugin entry with a namespace; treat that entry as the same base workflow, not as an agent ID.

Use this skill whenever the user invokes `/hawkins`, `$hawkins`, `/hawkins:<agent>`, `$hawkins:<agent>`, or asks to run the HAWKINS engineering workflow. The installed plugin intentionally exposes only this front-door skill; role skills and harness-native agents are project-scoped outputs created after `init`.

## 1. Load context; setup is optional

Read the project's existing instructions and resolve `.hawkins.md` before planning: prefer the project (or nearest parent workspace) copy, then use `HAWKINS_CONTEXT_DIR/.hawkins.md` when configured. Load its output voice, invariants, verification commands, and protected boundaries, and report which context source was used. If the installed skill includes `reference/AGENTS.md`, read it for the full role definitions and workflow; in a plugin checkout, read `../../AGENTS.md` instead when that file is present; project-specific instructions and the user's task still determine scope.

A missing `.hawkins.md` is not a setup gate. Inspect the repository and proceed with the task using the installed voice policy (default `adaptive`). Ask only if missing information materially affects that task. Do not create project configuration or install profiles merely because this skill is installed globally. `HAWKINS_CONTEXT_DIR` is an optional external context directory; it is never a reason to copy context into the project.

For an explicit `$hawkins init`, `/hawkins init`, `setup`, or `teach` request, read [reference/setup.md](reference/setup.md), ask whether setup belongs in the current app/project or outside it as a user-level install, and require the same four-question Q&A through the invoking harness's built-in structured interface. If that interface is unavailable, stop and report the unsupported harness; do not fall back to ordinary chat or silently skip an unanswered setup question. Delegate the selected scope and completed answers to the existing CLI/setup engine. `list agents` and `doctor` do not require setup.

### Delegation

The front-door skill is the coordinator. For any non-trivial task, use the host's subagent/task tool to invoke `hopper` first with the translated brief. `hopper` may then invoke the named specialist agents in the envelope, in dependency order, and must integrate their handoffs before replying. If the host does not expose subagents, perform the same assignments sequentially and say that delegation was unavailable. Never silently do specialist work in the coordinator when a matching agent is available.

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
  - `build` / `feature` → **Mike (`mike`)** (scope if ambiguous) → **Dustin (`dustin`)** + **Max (`max`)** → **Nancy (`nancy`)** (cross-cutting: **The Party**, all 7 via **Hopper**)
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
4. Run the **Verification commands** recorded in `.hawkins.md` or discovered in the repository (narrowest meaningful check first, then impacted integration/build checks) after your final edit. If `.hawkins/workflow.py` is installed, advance phases and record evidence with `check`.
5. End with actual outcomes, changed/inspected paths, and any **Skipped / Not Checked / Known Risks**.

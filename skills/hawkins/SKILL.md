---
name: hawkins
description: "Run the HAWKINS engineering workflow on any task or subcommand. Automatically checks `.hawkins.md` project setup context (running one-time Q&A setup if missing) so future calls just invoke `/hawkins`."
argument-hint: "[init|setup|teach · build|debug|review|plan|incident|experiment|security|docs|ci · doctor|list agents|:<role>] [task]"
---

# HAWKINS

Use this skill whenever the user invokes `/hawkins`, `$hawkins`, or asks to run the HAWKINS engineering workflow.

## 1. Setup Gate (`.hawkins.md`)

Before routing work, check whether `.hawkins.md` exists at the project root:

- **If the command is `init`, `setup`, or `teach`**, or **if `.hawkins.md` does not exist**:
  1. Read `reference/setup.md` (alongside this `SKILL.md`).
  2. Scan the codebase read-only, run the short Setup Q&A with the user (offering detected defaults), and write `.hawkins.md` at the project root.
  3. Install or verify missing harness files if needed (`setup_plugin.py` if available, or inform the user of the CLI command).
  4. If the user supplied a task along with `/hawkins <task>` before setup existed, proceed directly to that task once `.hawkins.md` is saved. If they only asked to initialize, stop after confirming `.hawkins.md` and tell them that in future sessions they only need to call `/hawkins`.

- **If `.hawkins.md` already exists** (all future calls):
  1. Read `.hawkins.md` immediately and load its `Output voice`, `Critical invariants`, `Verification commands`, and `Protected boundaries`.
  2. Do **not** repeat the setup Q&A. Proceed straight to Section 2.

## 2. Subcommands and Routing

Respect the `Output voice` configured in `.hawkins.md` (default `adaptive`: keep Hawkins character and protocol names strictly internal unless the user used them in the current prompt; `neutral`: never expose Hawkins names; `themed`: concise coordination labels permitted without roleplay).

Dispatch the user's request after `/hawkins` (or the active task if invoked bare):

- **`init` | `setup` | `teach`** — **Hopper (`hopper`)** + **Robin (`robin`)** run or refresh `.hawkins.md` via `reference/setup.md`.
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

1. Honor all **Critical invariants** and **Protected boundaries** in `.hawkins.md`.
2. Choose the smallest effective crew; handle trivial single-file edits directly without over-orchestrating.
3. Keep read-only postures strictly read-only (`review`, `plan`, `incident`, `security` audit).
4. Run the **Verification commands** recorded in `.hawkins.md` (narrowest meaningful check first, then impacted integration/build checks) after your final edit. If `.hawkins/workflow.py` is installed, advance phases and record evidence with `check`.
5. End with actual outcomes, changed/inspected paths, and any **Skipped / Not Checked / Known Risks**.

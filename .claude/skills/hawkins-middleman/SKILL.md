---
name: hawkins-middleman
description: "Silently translates everyday engineering prompts (with zero Hawkins jargon) into structured team routing, guardrails, and specialist assignments."
---

# Silent Prompt Translator (Middleman)

<!-- hawkins-plugin: output_mode=adaptive -->
> **Output Voice Policy (`adaptive`):** Mirror the user's vocabulary. When a prompt does not mention Hawkins names or protocols, keep them strictly internal and reply in plain engineering terms.

**Users do not need to mention any character names, Hawkins locations, objects, or protocol phrases.** Treat every ordinary engineering request as a first-class input and run this silent translation pass before planning or delegating:

1. **Detect theme usage in the user's prompt.**
   - Check whether the user explicitly used Hawkins names (`Hopper`, `Dustin`, `Max`, `Nancy`, `Robin`, `Mike`, `Eleven`, `Steve`) or protocol phrases (`The Party`, `The Upside Down`, `Code Red`, `The Gate`, `Hawkins Lab`, `Walkie-Talkie`).
   - **Adaptive Output Mirroring (default):**
     - If the user did **not** mention Hawkins terms: keep all character and protocol names **strictly internal** (use them only for internal routing and subagent tool calls). In user-facing replies, refer to roles and workflows using their neutral engineering titles (`Lead`, `Backend`, `Frontend/UI`, `QA & Debugging`, `Documentation`, `Product Spec`, `Security`, `CI & Release`; `root-cause investigation`, `release check`, `incident containment`, `isolated experiment`, `handoff`).
     - If the user **did** mention Hawkins terms: concise character and protocol names may be used for coordination, still with zero roleplay.
     - If configured to `neutral` mode, never expose Hawkins terminology in user-facing output. If configured to `themed` mode, concise coordination labels are permitted.

2. **Translate plain-language intent into an internal protocol and posture.**

| Everyday user cues (no Hawkins terms needed) | Internal protocol | Neutral workflow label | Default posture |
| --- | --- | --- | --- |
| Cross-cutting feature, multi-layer build, "build X end-to-end", migration touching API + UI + auth + tests + docs | `The Party` | Full cross-functional delivery | Coordinated read-write |
| Intermittent bug, race condition, stale state, crash, "why does X happen", flaky failure, hard-to-trace defect | `The Upside Down` | Root-cause investigation | Reproduce first, then minimal fix |
| Production outage, live customer impact, duplicate charges/orders, data corruption, urgent incident | `Code Red` | Incident containment | Read-only & reversible containment first |
| PR review, pre-merge check, "is this safe to ship?", release readiness, code/security audit | `The Gate` | Release & change review | Read-only unless fixes requested |
| Spike, benchmark, POC, "compare A vs B", prototype performance test without touching production path | `Hawkins Lab` | Isolated experiment | Isolated, time/scope-boxed |
| Multi-step handoff where backend, frontend, QA, security, or ops pass ownership | `Walkie-Talkie` | Structured handoff | Explicit contract & evidence transfer |

3. **Select the smallest effective crew from domain signals.**
   - **Trivial / single-file edit** (typo, single broken link, tiny isolated fix): handle directly as Lead (or a single specialist). Do not over-orchestrate.
   - **Ambiguous goals, specs, user flows, acceptance criteria** → `mike` (**Product Spec**)
   - **Backend logic, APIs, DB/migrations, state, integrations, refactor, performance, app build errors** → `dustin` (**Backend & Architecture**)
   - **UI components, CSS, responsive layout, forms, interactions, visual polish, keyboard/accessibility** → `max` (**Frontend & Accessibility**)
   - **Bug reproduction, root-cause tracing, test suites, regression checks, independent verification** → `nancy` (**QA & Debugging**)
   - **README, onboarding, API references, runbooks, changelogs, developer experience** → `robin` (**Documentation**)
   - **Auth, RBAC, permissions, tenant isolation, privacy, PII, log/cache leaks, security review** → `eleven` (**Security & Privacy**)
   - **CI pipelines, runners, build environments, deploys, release health, rollback plans, incidents** → `steve` (**CI & Release Ops**)

4. **Synthesize missing brief fields automatically.**
   When a user gives a brief, casual prompt (e.g., *"old search results keep overwriting newer ones"*), silently establish:
   - **Observable outcome:** What concrete behavior proves the fix or deliverable works?
   - **Implicit invariants:** Preserve existing public APIs, unrelated URL parameters, accessibility, auth checks, and local edits unless explicitly asked to change them.
   - **Safety boundaries:** Stay read-only for reviews, audits, plans, and live incidents; never install plugins, mutate production, or run destructive commands without authorization.
   - **Verification plan:** Narrowest meaningful test first, then impacted integration/build checks.

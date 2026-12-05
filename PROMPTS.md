# Zero-Jargon Prompt Book

Paste any of these plain-English prompts directly into your coding agent from the project root. **None of these prompts mention Hawkins characters, places, objects, or protocol names**—the plugin's built-in translator (middleman) automatically routes each request to the right workflow, guardrails, and specialists, and keeps user-facing replies in neutral engineering language.

## How the middleman translates everyday prompts

| What you ask in plain English | Internal workflow selected | Roles activated (silent) | Default posture |
| --- | --- | --- | --- |
| Small single-file fix or typo | Focused execution | Lead or 1 specialist | Minimal diff |
| "Build X feature with URL state and filters" | Feature delivery | Backend + Frontend + QA (+ Docs) | Read-write |
| "Old search responses overwrite newer results" | Root-cause investigation | QA -> Backend/Frontend -> QA | Reproduce first |
| "Checkout form overflows at 360px / focus breaks" | UI & accessibility | Frontend + QA | Visual & a11y checks |
| "Add regression tests without touching app code" | Tests only | QA | Production untouched |
| "Rewrite local setup for a fresh checkout" | Documentation | Docs | Docs only |
| "Simplify pricing module without changing API" | Refactor / perf | Backend + QA | Invariants locked |
| "Review my PR against main, don't edit files" | Release & change review | Security + QA + Backend + Frontend | Read-only |
| "Customers are seeing duplicate orders after deploy" | Incident containment | CI/Release + QA + Security + Backend/Frontend + Docs | Read-only containment |
| "Compare virtualized table vs current on 5,000 rows" | Isolated experiment | Backend/Frontend + QA | Isolated prototype |
| "Revoked guests can still download CSV exports" | Access & privacy | Security -> Backend/Frontend -> QA | Boundary verification |
| "CI broke on Node 22 after the lockfile bump" | CI & release | CI/Release (+ Backend) | Diagnose drift first |
| "Build multi-tenant billing with RBAC, UI, CI & docs" | Full cross-functional delivery | All 7 specialists + structured handoffs | Coordinated delivery |

---

## Start with your own plain-English task

```text
Implement [outcome] for [user].
Start with [file, issue, screenshot, or reproduction].
Keep [existing behavior or compatibility guarantee] intact.
Stay within [scope]. Exclude [out of scope].
Done means [observable result] and [edge case] are verified with fresh checks.
Deliver [patch, review, plan, or documentation] plus verification evidence.
```

For a tiny change, one sentence is enough: *"Fix the broken installation link in README.md, verify the target, and leave the rest untouched."*

---

## 01 · Build a feature

```text
Add a "Show completed" checkbox to the task list.
Use the existing filter controls and keep the current default behavior.
Users must be able to combine the checkbox with search, reload the page
without losing the selection, and use browser Back to undo the change.
Keep unrelated URL parameters intact and don't add new dependencies.
Verify navigation and combined filters, update user help text if needed,
and report the checks run plus a short manual walkthrough.
```

## 02 · Diagnose and fix a tricky bug

```text
Investigate a stale search result bug: type "cat", then "cats". If the
first response arrives last, the UI displays results for "cat" even
though the input reads "cats".

Reproduce the ordering deterministically without sleeps. Trace which
update overwrites the screen, fix the root cause, and add a regression
test. Also check clearing the input while a request is pending. Report
what failed before the fix and what passed afterward.
```

## 03 · Improve an interface and accessibility

```text
Refine the checkout address form using the project's existing components
and design tokens. Keep labels, validation rules, submission behavior,
analytics, and field names compatible.

Check 360px and 1280px viewports for spacing, long addresses, inline
errors, and pending states. Make every field keyboard-usable. On failed
submission, move attention to the first error and associate each message
with its field. Prevent double-submit on rapid clicks. Note any behavior
that still needs a real browser check.
```

## 04 · Strengthen test coverage only

```text
Add regression tests for [module or endpoint] using the existing test
runner without changing production code. Map current assertions to the
behavior callers rely on, then cover success, one meaningful boundary,
and a realistic failure. Freeze time or use deterministic fixtures
instead of mocking the behavior under test.
```

## 05 · Fix onboarding documentation

```text
Rewrite the local setup section for a contributor starting from a fresh
clone. Derive runtime versions, package manager, config keys, and
commands from the repository. Use safe placeholders for secrets, give
one observable sign that startup succeeded, verify relative links, and
document one common failure with its fix. Flag any drift between README,
CI, and executable config.
```

## 06 · Simplify existing code

```text
Simplify [file or function] without changing public API signatures,
error shapes, dependencies, or unrelated formatting. Identify invariants
first, check whether an existing helper or platform primitive removes
duplication, and run the same behavior checks before and after. If the
abstraction earns its keep, leave it untouched and explain why.
```

## 07 · Review a pull request (read-only)

```text
Review the current branch against [base branch] without editing files.
Check authorization and data exposure, compatibility and failure paths,
regressions, and user-facing changes against actual callers and tests.
Rank actionable findings by impact with file/line, concrete trigger,
consequence, and smallest fix. Separate confirmed defects from open
questions.
```

## 08 · Plan a feature before coding (read-only)

```text
Plan how to add CSV export to [report]. Stay read-only and stop after
the plan. Trace where filters and permissions are enforced, check
reusable export utilities, and evaluate whether volume requires
streaming. Cover empty results, special characters, spreadsheet formula
handling, acceptance tests, and rollback. Ask only questions that would
materially change the implementation.
```

## 09 · Urgent production incident (read-only containment)

```text
After our most recent deploy, some customers are seeing duplicate
orders. Stay read-only. Compare release health, inspect sanitized event
timelines, trace retry and idempotency logic, and check client repeat
submissions. Recommend a reversible containment step, a recovery metric,
and rollback triggers. Do not change production, issue refunds, or
message customers.
```

## 10 · Release readiness check (read-only)

```text
Check whether [branch] is ready to merge into [base] and release. Stay
read-only. Verify [acceptance criteria], identify missing proof, and
rank release blockers. Return ready, blocked, or unverified with
supporting evidence. Do not publish or deploy.
```

## 11 · Run an isolated performance spike

```text
Run an isolated prototype comparing the current table rendering against
a virtualized list using 5,000 synthetic rows. Measure the same
interaction under identical conditions while preserving keyboard
navigation. Stop after one prototype, report measurements and tradeoffs,
and leave the production path untouched.
```

## 12 · Full cross-functional feature

```text
Build a shared multi-tenant project dashboard end-to-end: define member
and guest journeys, verify workspace isolation, align API contracts and
screen states, add workspace-switching regression tests, check CI and
release recovery, and update the guide. Keep changes cleanly coordinated
across layers and run a final release check before finishing.
```

## 13 · Check access & data exposure (read-only)

```text
Audit [report export] read-only for permission leaks. Trace access
checks from the request through the download using synthetic fixtures
comparing an owner, another workspace member, and a revoked guest.
Check whether caches or logs disclose sensitive data and provide a
negative regression test case for each finding.
```

## 14 · Investigate a broken CI run

```text
Compare [failed CI run] with [last green run]. Identify the earliest
failing command and separate runner, runtime, or dependency drift from
application errors. Reproduce locally if feasible and propose a minimal
fix plus recovery plan without touching live infrastructure.
```

---

## Testing the middleman locally (CLI)

Preview how the translator classifies any plain-English prompt before running your agent:

```sh
python3 -m core.translator "Revoked guests can still download CSV exports"
python3 -m core.translator "Customers are getting charged twice after today's deploy" --format json
```

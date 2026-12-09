# WF-003: Allow a short evidence handoff for routine work

**Status:** Complete | **Priority:** P2 | **Owner:** Backend & Architecture | **Dependencies:** None

**Source:** [Should-fix finding 3 and smallest workflow](../workflow-insights.md#the-smallest-workflow-worth-keeping). The six logical stages are useful; persisting each transition is unnecessary for every small task.

**Outcome:** A routine task can finish with scope, changed paths, actual checks, reviewer identity and remaining risks in its existing task/PR handoff. Interrupted, long-running or explicitly traceable work can keep using the resumable recorder.

**Scope:** [Instructions](../../AGENTS.md), [workflow CLI](../../workflow.py), [README walkthrough](../../README.md#resuming-a-task-and-recording-evidence), affected setup/skill guidance and [workflow tests](../../tests/test_workflow.py). Change the requirement deliberately; retain the existing SQLite recorder and evidence implementation.

**Tasks**

- [x] Define the routine versus persistent choice in existing guidance with a small documentation edit and an interrupted implementation example. Preserve any explicit user requirement for traceability.
- [x] Permit routine evidence in the existing task/PR without mandatory `start` and six `advance` calls. Require outcome, protected behavior, scope/owner, checks/results, reviewer and gaps.
- [x] State when to choose/resume persistent recording and how an initially routine task can hand off to it if interruption or traceability requires it.
- [x] Preserve evidence freshness, failed/skipped/mocked-subject rejection, failure history, retry reconciliation and interrupted-command recovery when the recorder is used.
- [x] Update walkthroughs and affected assertions without introducing a second persistence system or a new template collection.

**Acceptance and evidence**

- [x] A documented routine documentation task completes with real verification and a short handoff, without a mandatory database task or phase commands.
- [x] A persistent task can still resume after interruption and rejects stale or failed evidence; existing workflow/evidence regression checks pass.
- [x] Both paths preserve authorization, security/accessibility checks where applicable, explicit skipped checks and honest self-review versus independent review.
- [x] Record exact documentation checks and impacted workflow tests. Demonstrate both paths; do not call a prose example an exercised runtime path.

**Not included:** Removing SQLite, weakening verification, bypassing host permissions or creating an alternative merge gate.

**Evidence Block - 9 December 2026, Windows, Python 3.15.2.**

Changed `AGENTS.md`, `workflow.py` help, README, setup/skill guidance and `tests/test_documentation.py`; generated copies were refreshed through the builder. Routine work now uses its existing task/PR handoff with outcome, protected behavior, owner/scope, paths, commands/results, review identity and gaps. Interrupted, long-running or explicitly traceable work keeps the existing recorder and recovery checks.

| Exact command | Exit | Observed result |
| --- | ---: | --- |
| `python -B -m unittest discover -s tests -p test_documentation.py -v` | 0 | 3 tests passed. The published routine command succeeds against real temporary documentation and fails for a missing destination, without creating a database. The installed persistent walkthrough also completes. |
| `python -B -m unittest discover -s tests -p test_workflow.py -v` | 0 | 4 tests passed, captured by task `wf-001-004`: installed resume, stale-file rejection, failure history, reconciliation and interruption after a real command effect. |
| `python -B scripts/build_plugin.py --check` | 0 | Regenerated runtime and guidance match canonical files. |

Documentation received lead self-review; a separate QA reviewer checked recorder/companion changes and preserved boundaries. These are exercised temporary-workspace CLI paths, not prose-only examples. The interruption fixture deliberately exits at the crash window; it does not mock away verification or storage.

**Skipped / Not Checked / Known Risks:** Live host enforcement and non-Windows platforms were not exercised. Packaging validation requires unavailable `setuptools`; no dependency was installed.

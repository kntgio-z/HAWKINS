# WF-004: Select companion reports by task need

**Status:** Complete | **Priority:** P2 | **Owner:** Backend & Architecture | **Dependencies:** [WF-002](WF-002-scope-aware-routing.md)

**Source:** [Should-fix finding 4](../workflow-insights.md#should-fix). Installing a debt skill currently adds reporting work for applicable code tasks even when no debt inventory was requested.

**Outcome:** Task scope and risks select relevant reviews. Metadata discovery informs availability; it does not create extra completion requirements. Debt inventories remain request-driven.

**Scope:** [Capability selection](../../core/capabilities.py), [workflow gates](../../workflow.py), [companion guide](../companion-review.md), [capability tests](../../tests/test_capabilities.py), [companion workflow tests](../../tests/test_companion_workflow.py), instructions and affected generated outputs.

**Tasks**

- [x] Separate availability detection from the task's selected review requirements using existing task state and guidance.
- [x] Define selection from explicit requests and applicable risk/scope; preserve UI/accessibility and code-quality responsibilities without requiring unrelated reports.
- [x] Request a debt report only for an actual inventory request. Keep discovered companion features available for WF-007 rather than removing them.
- [x] Preserve unresolved blocking findings and current-input evidence. Disabling a feature or later reporting it unavailable must not erase an already recorded blocker.
- [x] Record meaningful unavailable-tool limitations for selected work and use built-in checks; do not report every irrelevant missing tool as a task gap.

**Acceptance and evidence**

- [x] Otherwise identical tasks with and without unrelated companion metadata have the same required work.
- [x] A targeted code task does not acquire a debt inventory merely because `ponytail-debt` is installed; explicitly requesting one selects it.
- [x] Applicable selected UI/review checks still run or disclose unavailability, and unresolved blockers still prevent claiming completion.
- [x] Existing freshness/retry regressions and focused available/unavailable/unknown metadata cases pass. Capture actual host results separately from synthetic metadata tests.
- [x] WF-007 can enable all integrations by default while this selection rule keeps execution proportional to the task.

**Not included:** Automatically executing detected skills, installing companions, requiring every enabled feature on every task or weakening safety checks when a companion is disabled.


**Evidence Block - 9 December 2026, Windows, Python 3.15.2.**

Changed `core/capabilities.py`, `workflow.py`, capability/companion tests and canonical companion guidance; regenerated distribution copies and host profiles. Plan's repeatable `--review ui|review|debt` selects optional reports independently of metadata. `--work` retains baseline code/UI responsibilities. Debt requires a requested inventory; unrelated absent tools add no gaps. Actual reports take precedence over discovery, and latest unresolved blockers survive missing selection/metadata and retries.

`python -B -m unittest discover -s tests -p test_capabilities.py -v` exited 0 with 5 tests passing, including available/unavailable/unknown metadata, explicit debt selection, historical blockers and current-input reporting. All 6 companion CLI cases reported `ok` in `python -B -m unittest discover -s tests -v`: selected report gates, retry/blocker preservation, metadata without unsolicited work, unavailable-tool reasons, changed-input review and inferred UI guidance. The broader run was intentionally stopped during redundant recorder tests; its profile mismatch was fixed and the affected 4-test adapter suite passed separately. Overall evidence is in the [queue](README.md#evidence-block).

`python -B -m unittest discover -s tests -p test_workflow.py -v` exited 0 with 4 tests passing; `python -B scripts/build_plugin.py --check` exited 0. Separate QA review found a false missing-host-result gap; it was fixed, rechecked and covered by a regression. Metadata fixtures and host-reported observations are synthetic; no live companion execution is claimed. A development run loaded the earlier missing-metadata assertion before its correction and exited 1; the integrated case now verifies the actual unavailable reason and passed.

**Skipped / Not Checked / Known Risks:** The broad suite did not complete; its remaining recorder cases passed in the separate suite. Live companions/hosts, Linux and wheel packaging with missing `setuptools` were not exercised. Availability is metadata, not proof of execution. Configuration toggles remain WF-007 work.

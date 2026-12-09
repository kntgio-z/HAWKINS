# WF-006: Record real task outcomes before expanding automation

**Status:** Complete | **Priority:** P3 | **Owner:** Lead & Integrator | **Dependencies:** [WF-003](WF-003-proportionate-evidence.md)

**Source:** [Recommended next changes](../workflow-insights.md#recommended-next-changes), [measure-before-expanding comparison](../workflow-insights.md#documented-intent-versus-implementation) and [benchmark archive](../../benchmarks/results/v1.0.0.md). The assessment reports zero observed participant runs; preparation is not a measured delivery gain.

**Outcome:** A small set of real tasks provides evidence for retaining, revising or deferring more automation. Use existing task/PR handoffs and recorder observations instead of a measurement service.

**Tasks**

- [x] Add concise guidance to the existing workflow documentation for recording accepted outcome, rework, elapsed effort and agent cost when actually available.
- [x] Identify the observation source and units. Mark unavailable cost/time as unknown rather than zero; separate wall time from active effort and measured cost from estimates.
- [x] Name who accepted the outcome and who reviewed it. Include scope, chosen crew, evidence path and material limitations so tasks can be interpreted fairly.
- [x] Collect real, authorized tasks in existing records; agree the representative comparison and decision criterion before claiming a benefit.
- [x] Summarize observed results in the existing benchmark/report location, preserving historical results and reporting sample size, failures, rework and uncertainty.

**Acceptance and evidence**

- [x] A reader can locate each reported observation in an existing task record; fabricated examples are clearly labeled and excluded from measured results.
- [x] Missing observations remain unknown, and a run without human acceptance is not counted as successful delivery.
- [x] Any comparative claim uses a stated baseline and comparable workloads. If there are still no participant runs, the report says so and makes no productivity claim.
- [x] Record document/link checks and the actual records reviewed. Completion of documentation alone does not establish a delivery improvement.

**Not included:** Telemetry collectors, dashboards, participant recruitment without authorization, extra runtime dependencies or a numeric savings claim based on guide bytes.

## Outcome and evidence

9 December 2026. The [outcome recording guidance](../../README.md#recording-real-task-outcomes) uses existing handoffs and recorder observations, with sources/units, explicit human acceptance, named reviewers, revision events, command failures, task wall time, active effort and measured versus estimated cost. No runtime code, schema, dependency, telemetry service or mandatory template was added.

The [existing results report](../../benchmarks/results/v1.0.0.md#repository-task-observations-wf-006) now records two real, authorized ticket-batch observations and links their original evidence. The requesting user explicitly said both batches were **not reviewed or accepted**, so the report counts **zero human-accepted deliveries**. Task elapsed time, active effort and actual cost remain unknown. The documented 1889.670-second test run is labeled command duration, not task effort. Known failures and corrective work remain visible; incomplete event logs do not become invented rework totals. The original benchmark history and scoreboard remain unchanged, with zero observed PulseLedger participant runs.

The user chose real repository tasks instead of PulseLedger and explicitly agreed the [matched baseline and decision rule](../../benchmarks/README.md#repository-task-comparison-wf-006): three needed tasks, independent direct/workflow attempts from the same starting code, matched host/model/scope/checks, human acceptance, no quality/rework regression and improved recorded active effort before considering more automation. This approves the plan only. No tasks were recruited, comparison runs started or future work scheduled.

**Decision:** Retain the current one-owner-first workflow and defer additional automation. WF-006 closes the recording guidance, retrospective evidence assessment and agreed comparison plan. It does not certify accepted delivery outcomes, a completed comparison or a measured improvement. Pending acceptance remains pending; future comparative data belongs in the existing records/report.

Records inspected: the earlier WF-001–004/WF-009 handoff, the WF-005/WF-007/WF-008 handoff, WF-009's evidence, the local recorder task `wf-001-004` (read-only), and the historical benchmark report/scoreboard. The local recorder has seven current evidence records and no human-acceptance/time/cost fields; `Complete` is a workflow phase, not acceptance. No `wf-005-008` recorder entry or tracked participant `run.json` was found. These observations do not assert anything about private external archives.

Lead implemented and self-reviewed these documentation changes. Historical independent QA reviews describe the earlier implementations; they are not independent review of this report. The human acceptance and baseline decisions above come from the requesting user's explicit replies in this session, not inference from a ticket status.

Changed paths: `README.md`, `benchmarks/README.md`, `benchmarks/results/v1.0.0.md`, this ticket and the ticket index. Existing staged edits were preserved; the local recorder and historical scoreboard were read without modification.

| Exact command | Exit / actual outcome |
| --- | --- |
| `python -B -m unittest discover -s tests -p test_documentation.py -k test_routine_documentation_example_without_recorder -v` | 0; the affected README example passed, including its missing-destination negative case. |
| `python -B -` (local links/anchors, observational facts and read-only record assertions) | 0; all local links/anchors across the five changed pages resolve; two pending batch rows, zero accepted deliveries/matched pairs, actual command duration and unknown task measurements confirmed against source records. |
| `git diff --quiet -- benchmarks/results/v1.0.0/scoreboard.json` and `git diff --cached --quiet -- benchmarks/results/v1.0.0/scoreboard.json` | 0 / 0; historical scoreboard unchanged. Working-file SHA-256: `3f39de915e680fdf522ae8cdf8c6389d21b78dd4fba553dca73819002cef899d`. |
| `git diff --check` | 0; no whitespace errors. |

The document assertions were repeated after final ticket/index edits. No runtime behavior changed; the full runtime suite and PulseLedger calibration were not rerun for prose-only changes.

**Skipped / Not Checked / Known Risks:** No matched comparison runs, accepted-delivery sample, task-wide time/effort or billing data. No productivity gain is claimed. No independent editorial review; this is Lead self-review. Historical benchmark calibration and live hosts were not rerun for this documentation-only change.

# Workflow completion and verification

All nine workflow improvements are implemented, and their completed ticket files have been retired. This page retains the outcomes, historical handoffs and production-check limits. The [workflow insights assessment](../workflow-insights.md) and [engineering workflow guide](../agentic-team-engineering-workflow.md) explain their original motivation. Original per-ticket evidence remains in the [immutable validation history](https://github.com/kntgio-z/HAWKINS/tree/acbb3c37b3c468417996124eb330e18b479f6368/docs/tickets).

Start with one owner, sequential work and the narrowest meaningful checks. Add specialists only for a concrete deliverable or independent review. Keep one authoritative context and existing human merge and release controls.

| Completed work | Status | Retained outcome | Canonical guidance or evidence |
| --- | --- | --- | --- |
| WF-001: Windows payload check | Complete | Equivalent launcher line endings pass while drift and path restrictions remain | [Builder and regression checks](../../../tests/test_plugin_bundle.py) |
| WF-002: Scope-aware routing | Complete | Narrow task scope takes precedence over broad delivery keywords | [Routing examples](../../../README.md#routing-examples) |
| WF-003: Proportionate evidence | Complete | Routine work uses a short handoff; interrupted work retains the recorder | [Routine work](../../../docs/usage.md#routine-work) and [recovery](../../../docs/usage.md#resuming-a-task-and-recording-evidence) |
| WF-004: Task-selected companion reports | Complete | Relevant reports are selected by task need; blockers survive opt-outs | [Companion review guidance](../../companion-review.md) |
| WF-005: Lean default context | Complete | Essential rules remain in default guides and details resolve on demand | [Context measurements](../context-size.md) |
| WF-006: Measure real outcomes | Complete | Recording guidance and honest observations remain separate from benefit claims | [Comparison baseline](../../../benchmarks/README.md#repository-task-comparison-wf-006) |
| WF-007: Configurable feature integration | Complete | Enabled defaults remain subject to scope, configuration and authorization | [Configuration and coverage](../../../skills/hawkins/reference/setup.md#optional-integrations-and-models) |
| WF-008: Per-task model choice | Complete | Inheritance is the default; overrides require validated native host support | [Model selection](../../../skills/hawkins/reference/setup.md#per-task-model-choice) |
| WF-009: Simple engineering workflow | Complete | Use the smallest complete change while preserving safety and human control | [Engineering rules](../../../AGENTS.md#shared-rules) |

All nine work items are complete. WF-005 reduced default guide bodies and shipped on-demand references; WF-007 established optional configuration and coverage; WF-008 adds validated task/subtask model plans with inheritance by default. WF-006 adds outcome-recording guidance, two retrospective observations and a user-agreed matched repository-task baseline. Both earlier batches remain unaccepted: zero successful deliveries or completed matched pairs are counted, and additional automation is deferred. No productivity gain is established. Shared schema, adapter, instruction and generated-payload changes retained one integration owner.

**Coverage is not blanket execution.** WF-007 integrates all supported workflow cases and advertised Impeccable/Ponytail features, enabled unless explicitly disabled. WF-004 decides which enabled features apply to the task. An enabled debt inventory remains request-driven; an unrelated installed skill adds no ceremony. Missing tools need an honest limitation and the relevant built-in checks, never a claim that detection executed them.

Keep the safeguards identified in the assessment: zero runtime dependencies, safe installation and explicit application, path restrictions, redaction, evidence freshness, interrupted-command recovery, meaningful tests, generated plugin payloads and all advertised host targets. Distinguish instructions, local records and controls actually enforced by a host. State reviewer identity and call self-review self-review.

Deferred unless real work demonstrates a need: an autonomous scheduler, new agents/frameworks, automatic worktree management, telemetry services, extra templates, memory infrastructure, a second merge gate and expansion to new hosts. Existing parallel writers still need isolated workspaces; no isolation automation is implied. No benchmark, cost, latency or productivity gain is established by these tickets.

## Earlier evidence: WF-001 through WF-004 and WF-009

9 December 2026; Windows, Python 3.15.2. Lead integrated the changes and self-reviewed documentation. A separate QA reviewer checked routing, evidence/report handling and all 15 regenerated Codex/Claude host files, including unchanged native controls. Plugin payloads were regenerated with the allowlisted builder. Existing staged edits were preserved.

| Exact command | Exit / outcome |
| --- | --- |
| `python -B -m unittest discover -s tests -p test_command_routing.py -v` | 0; 7 tests passed, including identical CLI/MCP tests-only routing. |
| `python -B -m unittest discover -s tests -p test_capabilities.py -v` | 0; latest 5 tests passed. |
| `python -B -m unittest discover -s tests -p test_documentation.py -v` | 0; 3 tests passed, including real routine and persistent examples. |
| `python -B -m unittest discover -s tests -p test_workflow.py -v` | 0; 4 recovery/freshness tests passed. |
| `python -B -m unittest discover -s tests -p test_plugin_bundle.py -v` | 0; 6 passed, 1 Windows symlink case skipped. |
| `python -B -m unittest discover -s tests -v` | Interrupted during repeated recorder cases after the focused suite passed. All 6 companion cases, context, host contracts, lifecycle, redaction and setup cases reported `ok`. One stale-profile failure was fixed and rechecked below; five live-host/symlink cases were skipped. This is not a completed passing full run. |
| `python -B -m unittest discover -s tests -p test_plugin.py -k AdapterAndBundleTests -v` | 0 after profile regeneration; all 4 passed, including the previously failing parity check. |
| `python -B scripts/build_plugin.py` / `python -B scripts/build_plugin.py --check` | 0 / 0; canonical payloads match and safety checks remain. |
| `python -B -` (local-link/newline assertions) | 0; 16 relevant pages, 89 local link targets; script and exact checked inputs captured in task `wf-001-004`. |
| `git diff --check` | 0; no whitespace errors. |

The local recorder task `wf-001-004` stores command arguments, results and source/test/configuration fingerprints. The full-suite process and its child were deliberately terminated to avoid repeating already verified recovery tests; temporary test effects were isolated from canonical files. No test failure or skip is certified as passing. No release or publication was performed.

**Skipped / Not Checked / Known Risks:** No completed fresh full-suite pass after generated-profile repair; the affected adapter suite passed. Five skipped cases cover opt-in Codex/Claude execution and unavailable Windows symlinks. Windows junction protection passed. Linux, live companion/host execution and wheel packaging were not checked (`setuptools` is absent; no dependency was installed). No performance or productivity improvement is claimed.

## WF-005, WF-007 and WF-008 handoff

Lean context, configuration-aware selection and optional native model plans are complete. Final guide bytes are Universal 16,308 (from 28,108), Codex 12,061 (from 23,861), and Cursor 8,604 (from 16,781); these are bytes, not token/cost observations. WF-006 was still open at this earlier handoff; its later completion below preserves the absence of human acceptance or comparative results.

9 December 2026, Windows, Python 3.15.2. Lead integrated and self-reviewed the final changes. A separate QA reviewer traced configuration precedence, blocker retention, native model plans, ordinary UI assessment safety, cross-layer UI selection and reference resolution. Its two supported routing findings were fixed and independently rechecked. All 15 existing Codex/Claude native files were regenerated from canonical instructions; plugin copies were regenerated through the allowlisted builder. The user's existing staged edits were retained.

| Exact command | Exit / outcome |
| --- | --- |
| `python -B -m unittest discover -s tests -v` | 1; completed all 152 cases in 1889.670 seconds: 146 passed, 5 skipped, 1 outdated global-doctor fixture failed (expected 6 files, observed 8 after adding one reference per host). The fixture was corrected; the fresh rerun below passed. This full run is not represented as green. |
| `python -B -m unittest discover -s tests -p test_doctor.py -k test_global_doctor_checks_real_files_and_only_selected_hosts -v` | 0; corrected case passed, including explicit discovery of `reference/companion-review.md`. No product logic or assertion strength was removed. |
| `python -B -m unittest discover -s tests -p test_config.py -v` | 0; 13 cases passed after the final shared assessment-intent fix. |
| `python -B -m unittest discover -s tests -p test_models.py -v` | 0; 6 cases passed. |
| `python -B -m unittest discover -s tests -p test_integration_settings.py -v` | 0; 5 cases passed, covering public CLI/MCP parity and all adapter contracts. |
| `python -B scripts/build_plugin.py` / `python -B scripts/build_plugin.py --check` | 0 / 0; generated payload current, with the new runtime modules and companion reference. |
| `python -B -m core.context_sizes` | 0; final measurements recorded in `docs/context-size.md`. |
| `python -B -` (local link/newline and installed-reference assertions) | 0; final pages and generated reference targets checked. |
| `git diff --check` | 0; no whitespace errors. |

The completed run plus the corrected-fixture rerun provide passing evidence for 147 distinct cases; five remain skipped. The full suite was not repeated after changing only that test's expected file counts. No remaining product failure was observed. Earlier integration failures remain recorded above rather than being recast as passing runs.

**Skipped / Not Checked / Known Risks:** Two opt-in live Codex/Claude checks and three unavailable Windows symlink cases were skipped; Windows junction protection passed. Live companions/model switching, non-Windows execution and wheel packaging were not checked (`setuptools` is absent; no dependency was installed). Generated/native-parameter fixtures establish guidance and planning contracts, not live execution. No cost, latency, productivity, release or publication claim is made.

## WF-006 handoff

9 December 2026. Outcome guidance and the [observational report](../../../benchmarks/results/v1.0.0.md#repository-task-observations-wf-006) are complete. The user explicitly kept both prior batches unaccepted and agreed three matched real repository-task comparisons before considering automation benefits. Two retrospective observations are recorded; accepted deliveries and matched pairs remain zero. Task effort/time/cost are unknown, historical failures remain visible, and no comparison was started or scheduled. Additional automation is deferred.

Lead wrote and self-reviewed five existing pages. The [outcome guidance](../../../docs/usage.md#recording-real-task-outcomes), [agreed baseline](../../../benchmarks/README.md#repository-task-comparison-wf-006) and observational report retain the enduring guidance and records after ticket retirement. Original checks passed for the routine README example, five-page links/anchors and observational facts, unchanged historical scoreboard and whitespace. Reviewed sources were the earlier ticket handoffs, WF-009 evidence, local recorder task `wf-001-004` and the historical benchmark report/scoreboard. The previous runtime evidence remains historical; no delivery gain was inferred.

**Skipped / Not Checked / Known Risks:** No accepted-delivery sample, matched runs, task-wide time/effort or billing evidence; no independent editorial review. Full runtime tests, historical calibration and live hosts were not rerun for this prose-only change. No productivity improvement is claimed.


## Production verification

9 December 2026. The [supported-runtime CI run](https://github.com/kntgio-z/HAWKINS/actions/runs/48237890718) passed for code candidate `2b37cfe`: all four jobs built and installed a standalone wheel into a clean environment, initialized an unrelated project, ran the full suite and validated the generated payload. Each job ran 156 cases: **153 passed, three skipped**. This is local-tool and distribution acceptance; it does not establish live host/model execution or authorize a merge or release.

| Runtime | Windows | Ubuntu |
| --- | --- | --- |
| Python 3.10 | Full tests, isolated wheel and payload checks passed | Full tests, isolated wheel and payload checks passed |
| Python 3.12 | Full tests, isolated wheel and payload checks passed | Full tests, isolated wheel and payload checks passed |

Corrections preserve read-only review/planning through CLI/MCP, explicit roles and opt-outs; narrow docs/tests ownership; existing security-audit categories; and implementation scope for actual build requests. Config loading rejects real internal/external Windows junctions even without the native junction helper, with resolved containment as a fallback. Runtime dependencies remain empty.

Failures remain part of the evidence. The local Python 3.15 run completed 156 cases in 2050.568 seconds with 149 passed, six skipped and one installed-MCP category regression; the existing assertion passed after the routing correction. The [first CI run](https://github.com/kntgio-z/HAWKINS/actions/runs/48235404067) failed Windows wheel smoke checks because the fixture compared an 8.3 temp alias with the CLI's canonical path. The smoke fixture now resolves its root; an actual directory-alias check passed. The [second CI run](https://github.com/kntgio-z/HAWKINS/actions/runs/48236285973) reached the Windows suite and exposed four fixture failures and one fixture error. Canonical expected paths, the direct recorder fixture and the MCP reference assertion were corrected without weakening product guards or redaction. All 16 affected cases passed locally with real 8.3 aliases, and the MCP case explicitly verifies a synthetic secret is absent. The subsequent complete green matrix above supersedes those failures without erasing them.

Lead implemented and self-reviewed the corrections; no independent review is claimed. The local recorder task `production-readiness-dec09` retains source fingerprints, command results, failure reconciliation and the actual GitHub receipt. Other local checks passed: generated-payload drift, the benchmark protocol self-check and the clean wheel CLI smoke. The historical benchmark scoreboard and observation data are unchanged; accepted deliveries and matched pairs remain zero, with no productivity claim.

The completed assessment and WF-006 ticket were removed only after the four matrix jobs cleared. Outcome guidance, comparison rules and observations remain in the existing README and benchmark pages. The validation branch is `codex/production-readiness-20261209`; the original workspace staging is preserved for human integration.

Cleanup checks passed: `python -B -m unittest discover -s tests -p test_documentation.py -v` ran three cases successfully; one-off assertions checked four pages, 43 local links/anchors, both deletions and the absence of inbound source references. Historical benchmark files match the first validation snapshot. The final wheel build and `scripts/check_wheel.py` smoke passed; all 22 canonical inputs and final README metadata match, with zero runtime dependencies. Local wheel SHA-256: `5c1143d7ed90049745c4bef8b5f3d2813c678f99de14e19aa2c0ec93be566990`. The subsequent validation-branch CI run checks the cleaned tree.

**Skipped / Not Checked / Known Risks:** All jobs skip the two opt-in live Codex/Claude checks. Windows additionally skips the Unix config-file symlink case; Ubuntu additionally skips the Windows installer-junction case. Each platform exercises its native path cases, including the Windows config-junction fallback on Python 3.10. Live host/model execution and independent review are unverified. Three pre-existing intentional Markdown hard breaks in `docs/agentic-team-engineering-workflow.md` remain visible to the whole-candidate whitespace check; newly edited content has no whitespace findings.


## Remaining ticket retirement

The eight remaining WF-001?WF-005 and WF-007?WF-009 ticket files were checked against the validated `acbb3c3` snapshot: all were complete, with 81 checked items and no unchecked items. Their completed files were removed, while canonical guidance, the historical handoff anchors above and immutable per-ticket evidence remain available. This cleanup changes documentation only. Historical human acceptance, timings, costs and benchmark results remain as recorded; ticket retirement is not acceptance of a measured delivery gain.

Lead performed this cleanup and self-review. Local links, README examples, wheel metadata and the subsequent validation-branch CI run verify the resulting tree. Live host/model execution and independent review remain outside this cleanup's verified scope.

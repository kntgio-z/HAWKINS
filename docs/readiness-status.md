# Readiness ticket status

December 6, 2026. Four of the five outstanding local tickets closed in this pass, bringing the total to **16 of 17 closed**. The GitHub issue query returned zero open issues. PRD-017 remains open pending controlled model runs.

| Ticket | Status | Evidence |
| --- | --- | --- |
| PRD-003 · Instruction size | Closed | Six project guides fell from 21,326 bytes to between 17,016 and 17,114 bytes. Tests reconstructed the original instructions from all seven native profiles in each voice mode. [Per-target measurements](context-size.md) |
| PRD-011 · UI review | Closed | A declared UI change or matching evidence file activates review guidance. Subprocess tests cover blocking findings, explicit resolution and an unavailable host hook. [Companion workflow](companion-review.md) |
| PRD-012 · Code review and debt | Closed | Tests followed an open finding across retry, required a resolution and checked deferred debt and availability gaps in the handoff. [Companion workflow](companion-review.md) |
| PRD-016 · Benchmark fixture and protocol | Closed | Nine clean participant clones shared the same fixture and prompt. The scorer reproduced expected medians on synthetic records. The evaluator accepted all four positive controls and rejected all four negative controls. [Evaluator evidence and scoreboard](../benchmarks/results/v1.0.0.md) |
| PRD-017 · Controlled benchmark sign-off | Open | No qualifying model runs were recorded. Each arm requires three fresh runs under matched conditions. Arm C requires active companion hooks, which were excluded from this task. |

On December 8, PRD-017 preparation was verified using synthetic records. All nine controlled trials remain pending. The repository now distributes project files through the local installer. [Sign-off record](../benchmarks/results/v1.0.0.md)

## December 6 documentation and verification

The README now distinguishes generated profiles from checked-in marketplace shortcuts, describes installer conflict and legacy-upgrade behavior, and identifies which host checks require live verification. Unsupported CI and license badges were removed. The Antigravity manifest version now matches the canonical manifest. The prompt book identifies suggested teams as examples. Tests execute the five published routing examples and the complete workflow walkthrough, including comparison with the published Evidence Block.

| Command | Outcome |
| --- | --- |
| `gh issue list --repo kntgio-z/HAWKINS --state open --limit 1000 --json number,title` | Exit 0. Empty list. |
| `python -m core.context_sizes` | Exit 0. Measured all 11 targets. |
| `python -m unittest discover -s tests -v` | Exit 0. Of 57 tests, 56 passed and one was skipped for unavailable Windows symlink privileges. |
| `python benchmarks/test_protocol.py -v` | Exit 0. Verified preparation, empty scores, matched controls, medians and rejection of missing control data. |
| `python -m unittest tests.test_documentation tests.test_context tests.test_companion_workflow tests.test_host_contract -v` | Exit 0. All 12 tests passed. An earlier verification attempt timed out during a disposable workflow handoff. The workflow retained that failure and the fresh evidence. |

The local workflow ledger records the exact command, declared files, revision fingerprint, exit status and output under task `backlog-dec06`. Run `python workflow.py backlog-dec06 status` in the original workspace to inspect it.

## Skipped / Not Checked / Known Risks

- Windows denied symbolic-link creation for one installer regression. The Windows junction regression passed.
- Host integration tests inspect generated files and use synthetic companion reports. Live client loading, permissions and third-party hook behavior remain unverified.
- Model claim accuracy, companion effects, token cost and comparative performance remain unmeasured. The benchmark requires a host with reproducible model and tool settings.

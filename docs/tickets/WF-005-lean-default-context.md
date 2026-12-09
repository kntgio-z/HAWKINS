# WF-005: Keep essential rules in default context

**Status:** Complete | **Priority:** P2 | **Owner:** Documentation | **Dependencies:** [WF-002](WF-002-scope-aware-routing.md), [WF-003](WF-003-proportionate-evidence.md), [WF-004](WF-004-task-selected-companion-reports.md)

**Source:** [What should stay and context-size insight](../workflow-insights.md#what-should-stay). The assessment reports guide-body byte sizes, not token cost or measured model performance.

**Outcome:** Default instructions communicate ownership, scope, safety, verification and escalation concisely. Detailed specialist and companion playbooks remain reachable when relevant.

**Scope:** Canonical [instructions](../../AGENTS.md), [adapter rendering](../../core/adapters.py), existing role/skill references, [context-size utility](../../core/context_sizes.py), [context-size report](../context-size.md) and affected generated outputs. Maintain one source of truth and all existing supported targets.

**Tasks**

- [x] Capture baseline guide-body bytes with `python -B -m core.context_sizes` and identify repeated detail rather than inventing a target reduction.
- [x] Move nonessential repeated playbook detail behind existing references where hosts can resolve it. Retain required safety and workflow rules in the default path.
- [x] Preserve parser contracts in `core/schema.py` and ensure generated specialist instructions still contain the guidance needed for their assignment.
- [x] Verify reference resolution for local installs and distributed payloads; keep a safe self-contained path where a host cannot load references.
- [x] Refresh the size report with actual before/after bytes and limitations; check task-specific details can still be found without guessing.

**Acceptance and evidence**

- [x] Default guide bodies are smaller for changed targets, with exact before/after byte measurements and no unsupported token, latency or cost claims.
- [x] Safety, explicit authorization, scoped ownership, evidence requirements, recovery and honest review identity remain available on every supported path.
- [x] Documentation, context and impacted host-contract tests pass; generated payloads contain valid references and pass their drift check.

**Not included:** A context optimization service, new memory infrastructure, removal of advertised adapters or duplication of project context.

## Evidence Block

9 December 2026, Windows, Python 3.15.2. Documentation owner implemented and self-reviewed the canonical guide and reference changes. Existing staged edits were preserved. Full specialist bodies and parser headings remain; no schema change was needed. Detailed companion guidance moved to the existing `docs/companion-review.md`, which adapters copy into front-door skills and universal/MCP runtime references. See the [size report](../context-size.md) for all ten exact before/after measurements: Universal 28,108 to 16,308 bytes; Codex 23,861 to 12,061; Cursor 16,781 to 8,604. These are guide-body byte measurements, not measured model or delivery improvements.

| Exact command | Exit / outcome |
| --- | --- |
| `python -B -m core.context_sizes` | 0 before and after; nine guide bodies smaller, MCP remains 0. |
| `python -B -m unittest discover -s tests -p test_context.py -v` | 0; 8 tests passed, covering native-profile parity across voice modes, project/bootstrap/global/runtime references and essential safety rules. |
| `python -B -m unittest discover -s tests -p test_host_contract.py -v` | 1 during concurrent WF-007 integration; 9 tests passed (including native read-only controls and Windows junction protection), installed CLI case failed because new `core.config` was not yet copied into the runtime. Rerun required after integration. |
| `python -B -m unittest discover -s tests -p test_documentation.py -v` | 1 during concurrent WF-007 integration; routine and routing examples passed, persistent walkthrough failed on that same missing runtime module. Rerun required after integration. |
| `python -B -m unittest discover -s tests -p test_host_contract.py -v` (rerun) | 0 after the integration owner added the new runtime modules; 10 tests passed, including installed CLI loading and native controls. |
| `python -B -m unittest discover -s tests -p test_documentation.py -v` (rerun) | 0 after the runtime-copy fix; 3 tests passed, including the complete persistent walkthrough. |
| `python -B -m unittest discover -s tests -p test_global_install.py -v` | 1; 3 passed, 1 Windows symlink case skipped, and the expected-file fixture failed because it omitted the new companion reference. The fixture was updated; affected rerun below passed. |
| `python -B -m unittest discover -s tests -p test_global_install.py -k test_preview_apply_and_repeat_install -v` | 0; 1 test passed after the fixture update, verifying preview, repeated global install and the new reference in both host directories. |
| `git diff --check -- AGENTS.md core/adapters.py docs/companion-review.md docs/context-size.md tests/test_context.py` | 0. |

**Original implementation gaps:** Final integration below verified generated profiles and payload drift, and adds independent QA evidence. The earlier documentation-only work received self-review.

## Final integration evidence

Complete after canonical profile/payload regeneration, independent QA and the final integration checks. The [shared command evidence](README.md#wf-005-wf-007-and-wf-008-handoff) records exact exits and the full run's stale-fixture failure followed by its passing focused rerun. Across those runs, 147 distinct executable cases passed and five were skipped. The original full run is not claimed as green. Existing staged edits were preserved.

**Skipped / Not Checked / Known Risks:** Five opt-in live-host/symlink cases; no live companion/model execution, non-Windows run or wheel packaging (`setuptools` absent). The full suite was not repeated after the fixture-only correction. No efficiency, productivity or release claim is made.

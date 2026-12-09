# WF-002: Route by concrete task scope before broad keywords

**Status:** Complete | **Priority:** P2 | **Owner:** Backend & Architecture | **Dependencies:** None

**Source:** [Should-fix finding 2](../workflow-insights.md#should-fix). The assessment reports that `Add an end-to-end test for the API response parser` becomes a full-team feature brief.

**Outcome:** A tests-only request stays tests-only even when its wording contains `end-to-end` or `API`. Every assigned role has a concrete deliverable; routine work starts with one owner.

**Scope:** Existing [translator](../../core/translator.py), [schema](../../core/schema.py), [instructions](../../AGENTS.md), [manifest](../../workflow.json), [routing tests](../../tests/test_command_routing.py) and affected generated outputs. Align descriptions and examples with actual behavior. This package emits briefs; it does not launch or schedule agents.

**Tasks**

- [x] Add the reported tests-only example as a failing regression and inspect nearby routing cases.
- [x] Give explicit narrow scope precedence over generic full-delivery keywords using existing routing logic.
- [x] Require a stated deliverable for each role in cross-functional work. Preserve explicit role requests and the lead's ability to coordinate necessary specialists.
- [x] Align full-team wording across instructions, schema, manifest and relevant examples; regenerate distribution outputs rather than editing copies independently.
- [x] Keep sequential work as the default; preserve ownership contracts and isolation for concurrent writers.

**Acceptance and evidence**

- [x] The reported example produces a tests-only brief with the smallest appropriate crew and no unrelated UI, security, release or documentation assignments.
- [x] A genuine API/UI/auth feature still receives necessary workstreams; an explicit specialist request retains command precedence.
- [x] Review and incident requests retain their read-only boundaries; ordinary phrasing retains neutral output.
- [x] Existing routing tests and impacted CLI/MCP tests pass, with regression examples, exact commands and returned assignments captured.
- [x] Inspect the combined source/generated diff for policy contradictions and run the payload check after WF-001 is available; report that baseline blocker if it remains.

**Not included:** New routing frameworks, task schedulers, automatic worktrees or forced independent review for trivial changes.

**Evidence Block — Windows checkout, Python CLI, 9 December 2026.**

The routing regression was run before changing the translator: `python -B -m unittest discover -s tests -p test_command_routing.py -v` exited 1 with four failed subcases, including the reported request being classified as `feature` and an API/UI/auth feature receiving all seven specialists. After the fix, the same command exited 0 with 7 tests passing. The suite exercises real CLI translation and the MCP request handler and checks that their JSON briefs agree.

`Add an end-to-end test for the API response parser` now returns `tests_only`, `focused_delivery`, `solo`, with only QA (`nancy`). `Build an end-to-end API UI auth feature` and `Build a multi-tenant dashboard end-to-end` select Security, Backend, Frontend and QA (`eleven`, `dustin`, `max`, `nancy`). Extra planning, documentation and CI work selects those roles only when present in scope. Each assignment states its deliverable. The protocol schema and manifest have no fixed cross-functional crew.

`python -B -m unittest discover -s tests -p test_plugin.py -v` exited 0: 34 tests ran, 33 passed and one Windows symlink test was skipped because symlinks were unavailable. Coverage includes explicit specialist selection, neutral output, read-only review/incident posture and installer/MCP smoke checks. Review so far is implementer self-review; the lead owns instruction/example alignment, final generated payload checks and integration review.

`python -B -m unittest discover -s tests -p test_cli_readiness.py -v` exited 0 with 3 tests passing. `python -B -m unittest discover -s tests -p test_mcp_readiness.py -v` exited 0 with 2 tests passing. These exercise preview/apply safety, published translation formats and installed MCP setup/error recovery in disposable projects.

After the final source edit, `python -B -m unittest discover -s tests -p test_plugin.py -k TranslatorMiddlemanTests -v` exited 0 with 21 tests passing; the 7-test routing suite also passed against that edit.

**Skipped / Not Checked / Known Risks:** Live agent hosts and non-Windows platforms were not exercised. The router remains keyword-based and emits briefs; it does not execute agents. Final payload and documentation verification are recorded below.

**Integration evidence - 9 December 2026.** Canonical `AGENTS.md`, the front-door skill and README examples now match scoped routing. `python -B scripts/build_plugin.py` and `python -B scripts/build_plugin.py --check` each exited 0 after regeneration. The separate QA reviewer checked neutral output, explicit-role precedence, scoped feature assignments and read-only review/incident boundaries. `git diff --check` exited 0. The remaining queue is unchanged.

**Final generated-profile verification:** The broad run exposed stale checked-in Codex profiles after the shared-rule edit. Existing `render_codex` / `render_claude` outputs refreshed 15 host files. `python -B -m unittest discover -s tests -p test_plugin.py -k AdapterAndBundleTests -v` then exited 0 with 4 tests passing. A separate reviewer asserted all 15 files match their renderers and native permission/tool headers match HEAD; exit 0, no findings. The broad run's earlier failure is retained rather than reported as a full-suite pass.

# WF-001: Accept equivalent launcher line endings on Windows

**Status:** Complete | **Priority:** P1 | **Owner:** CI & Release | **Dependencies:** None

**Source:** [Must-fix finding 1](../workflow-insights.md#must-fix). The assessment observed `python -B scripts/build_plugin.py --check` exiting 1 on a CRLF checkout despite equivalent launcher text. This is recorded evidence, not a fresh reproduction by this ticket.

**Outcome:** A normal Windows checkout passes the payload check when generated content is semantically unchanged; real drift and unexpected payload files still fail.

**Scope:** [Builder](../../scripts/build_plugin.py), repository line-ending policy if needed, [bundle tests](../../tests/test_plugin_bundle.py) and the generated launcher. Use one narrow fix: declare LF for that launcher or normalize its generated-text comparison. Preserve byte comparisons for unrelated payloads and binary assets. Do not delete the allowlist or maintain a separate plugin implementation.

**Tasks**

- [x] Reproduce the assessment's command and inspect `git ls-files --eol plugins/hawkins/skills/hawkins/runtime/hawkins_cli.py`.
- [x] Apply the smallest line-ending fix, preserving path and payload safety checks.
- [x] Add or adapt a focused regression case for LF/CRLF equivalence and a genuine text change; retain unexpected-file rejection.
- [x] Regenerate affected payloads through the builder if needed and inspect the resulting diff.

**Acceptance and evidence**

- [x] Equivalent LF and CRLF launcher fixtures pass the supported policy; changing a statement or adding an unexpected payload file fails.
- [x] `python -B -m unittest discover -s tests -p test_plugin_bundle.py -v` passes.
- [x] `python -B scripts/build_plugin.py --check` passes in the Windows checkout; report any platform not exercised. If choosing `.gitattributes`, verify a clean checkout or isolated renormalization fixture rather than assuming existing bytes changed.
- [x] Record exact commands, exits, fixture/platform details and changed paths. Keep existing Ubuntu CI behavior intact.

**Not included:** Broad line-ending rewrites, CI replacement, publishing or release authorization.


**Evidence Block - 9 December 2026, Windows checkout; implementation self-review.**

Changed paths: `scripts/build_plugin.py`, `tests/test_plugin_bundle.py` and this ticket. Only the generated launcher comparison normalizes CRLF to LF; other text and binary payloads still compare byte-for-byte. No payload regeneration was needed for this builder/test-only fix; the existing CRLF launcher was retained and checked successfully. The combined diff preserves the allowlist and redirected-path checks.

| Exact command | Exit | Observed result / tested paths |
| --- | ---: | --- |
| `python -B scripts/build_plugin.py --check` (before fix) | 1 | Reproduced stale `skills/hawkins/runtime/hawkins_cli.py`. |
| `git ls-files --eol plugins/hawkins/skills/hawkins/runtime/hawkins_cli.py` | 0 | `i/lf w/crlf`: normal Windows checkout conversion. |
| `python -B -m unittest discover -s tests -p test_plugin_bundle.py -v` (new regression, before fix) | 1 | CRLF launcher regression and current-payload check failed; LF/content-drift and unrelated byte comparisons retained their expected behavior. |
| `python -B -m unittest discover -s tests -p test_plugin_bundle.py -v` (after fix) | 0 | 7 tests run: 6 passed, 1 skipped. LF and CRLF fixtures pass; changed statements and unexpected payload files fail; unrelated text/binary byte differences fail. Disposable project installation also passes. |
| `python -B scripts/build_plugin.py --check` (after fix) | 0 | Existing Windows payload passes without rewriting its launcher. |

**Skipped / Not Checked / Known Risks:** The redirected-payload symlink test was skipped because this Windows host does not permit symlink creation; no assertions were replaced with mocks. Ubuntu/live CI was not run. No CI configuration changed.

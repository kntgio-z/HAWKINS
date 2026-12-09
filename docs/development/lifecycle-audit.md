# Installation and delegation audit

## Supplied Windows setup transcript

| Observation | What the execution establishes | Recovery |
|---|---|---|
| `--target both` failed | The target parser accepts comma-separated target IDs. The global hosts are Codex and Claude. | Use `--target codex,claude` in a single invocation so preflight covers both destinations. |
| Codex reported two conflicts and exited 2 | Content differed at those destinations. Neither ownership nor an unchanged legacy installation follows from a mismatch. The PowerShell exit guard skipped Claude. | Inspect the differing files. Preserve edits and preview again. |
| `--global --apply --upgrade` failed | The recorded CLI rejected the combination. A project migration procedure does not establish global upgrade eligibility. | Consult the executing version's setup help. |
| Doctor validated adapters | The selected templates rendered. Installation, native discovery and invocation require separate evidence. | Check installed contents and the active host. |
| The transcript calls this a dry run | `--apply` requested writes. The recorded conflict prevented them. | Omit `--apply` for a global preview. Use `hawkins init --dry-run` for project init previews. |
| Two dollar signs appear in a displayed command | The transcript also shows a single-dollar command. The exact executed input cannot be reconstructed. | Use a single PowerShell variable prefix. |
| `--setup-help` is absent from inner parser usage | The outer `hawkins_cli.py` dispatcher handles this argument. The installed executable advertised it when checked. | Invoke `hawkins --setup-help` without additional arguments. |
| Project context reportedly remained unconfigured | Global bootstrap writes user skills. The supplied log contains no inspection of the project's context. | Use `hawkins context` from the project root with the updated CLI. |

## Setup-question coverage

| Decision or field | When presented in chat | Passed to the installer |
|---|---|---|
| User installation or project setup | At entry | `--global` or `init` |
| Host selection | Both scopes | Global `--target` or project `targets` |
| Project or external storage | Project setup | Local default or `--context-dir DIR`. Supply the same directory through `HAWKINS_CONTEXT_DIR` on later runs. |
| Purpose and users | Confirm discovered or supplied description | `project_summary` |
| Constraints and protected areas | Confirm any project-specific restrictions | `boundaries`, with `invariants` available for an explicit override |
| Verification | Confirm commands from repository or user | `verification` |
| Voice and local workflow | Show computed defaults and honor requested overrides | `output_mode`, `include_workflow` |
| Apply or cancel | After preview | Explicit apply or stop |

For host-specific discovery and permissions see [harness validation](harness-validation.md). For the upstream context lookup and the pinned Impeccable implementation see [Impeccable init](../impeccable-init.md).

## Installation and recovery with the updated CLI

From the checkout, substitute `python -B hawkins_cli.py` for `hawkins` to select this implementation explicitly. Run project commands from the intended project root when using the installed executable.

```sh
hawkins --global --target codex,claude
hawkins --global --target codex,claude --apply
hawkins --global --doctor --target codex,claude
hawkins --global --target codex,claude --upgrade
hawkins --global --target codex,claude --upgrade --apply
hawkins init --target codex --dry-run
hawkins init --target codex
hawkins context
```

The two upgrade commands preview and apply, respectively. Unknown content blocks the entire selected set. Recognition covers revision `b386cbf` and the adaptive skill and playbook from `41e0cfa0`. Use project `init --refresh` to update existing context. Git history identified the four differing installed files as the older adaptive distribution. A real-home preview exited 0. Applying the upgrade to disposable copies produced four byte-identical backups and six current files. The real installation received only a preview.

## Requirements and execution evidence

| Requirement | Implementation and evidence | Status |
|---|---|---|
| 2, 11. Establish state and explain transcript | CLI/parser inspection, real installed file checks, version probes, transcript table above. Historical shell rendering and provenance of differing bytes cannot be recovered. | PARTIALLY RESOLVED |
| 3, 4. Bootstrap and initialize | `core/adapters.py`, package builder and `test_project_lifecycle.py`. Each of ten targets runs preview, bootstrap, init, repeat in its own project. Claude marketplace installation also exercised. Native client discovery coverage varies. | PARTIALLY RESOLVED |
| 5, 6. HAWKINS and Hopper delegation | `core/translator.py`, coordinator instructions and command-routing tests. This Codex session invoked six named specialists, received handoffs and encountered a real thread limit. Fresh-install routing in each host remains unobserved. | PARTIALLY RESOLVED |
| 7. Skills and native profiles | `core/adapters.py`, host contract tests and live OpenCode profile inspection. Universal, MCP and instruction-only hosts lack a uniform native agent registry. | PARTIALLY RESOLVED |
| 8. Impeccable research | Pinned upstream source in the companion research report. Local-first fallback adopted, with project-keyed external files to prevent cross-project reuse. | RESOLVED AND VERIFIED |
| 9. Setup questionnaire | Setup reference, matrix above and `tests/test_setup_qa.py`. Structured prompting depends on the active session. Live dialogues across clients remain unverified. | PARTIALLY RESOLVED |
| 10. External configuration | `core/context.py`, CLI context lookup, separate-process and same-named-project tests. Later sessions require the configured external root. | RESOLVED AND VERIFIED |
| 12. Upgrade and diagnostics | `setup_plugin.py`, tests for global, doctor, setup, conflicts and retries. Backups verified on a disposable installation. Unknown versions remain protected. | RESOLVED AND VERIFIED |
| 13–15. End-to-end acceptance and reporting | CLI subprocess matrix, native Claude local marketplace installation, OpenCode agent discovery and Codex session handoffs. Interactive client behavior across all installations remains open. | PARTIALLY RESOLVED |

The plugin launcher retains its previous path. Runtime modules now live at the plugin root so recursive skill discovery reaches one definition. Canonical changes are in the CLI, setup engine, adapters, context resolver, translator and skill instructions. The generated plugin mirrors these sources. Packaging changes include a wheel smoke test and CI coverage. No user plugins were updated by this audit.

## Final checks on Windows, Python 3.12.6

| Command | Observed result | Exit |
|---|---|---|
| `$env:HAWKINS_TEST_CLAUDE='1'; python -B -m unittest discover -s tests` | 113 tests in 76.493 seconds, 110 passed and three platform skips. Includes the ten-target packaged CLI lifecycle and Claude marketplace install. | 0 |
| `python -B scripts/build_plugin.py --check` | Committed-layout payload matches canonical files. | 0 |
| `claude.cmd plugin validate plugins/hawkins` | Claude Code 2.1.207 accepted the manifest. | 0 |
| `python -m pip wheel --no-build-isolation --no-deps --wheel-dir <temporary-directory> .` followed by `python -B scripts/check_wheel.py <built-wheel>` | A fresh virtual environment installed the wheel offline and initialized an unrelated project. | 0, 0 |
| `python -B hawkins_cli.py --global --doctor --target codex,claude` | Actual user installs had two current files and four differing files. | 1 |

The Windows run skipped symlink creation. Follow-up on Ubuntu caught a stale regression test: it linked the Codex profile directory but requested bootstrap, which writes elsewhere. The corrected test requests project initialization and checks for preflight rejection before any guide or external file is written. In an Ubuntu Python virtual environment, `python -B -m unittest discover -s tests` ran 113 tests and exited 0 with two skips (Windows junctions and the opt-in Claude install). All three real-symlink tests ran successfully there. The Windows run with the Claude check enabled passed 110 of 113 and skipped the three symlink checks. See the harness report for live delegation evidence.

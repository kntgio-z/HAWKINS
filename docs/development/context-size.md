# Generated instruction size

Run `python -B -m core.context_sizes` from the checkout to measure each adapter separately. These WF-005 measurements compare the existing staged checkout before this ticket with its smaller canonical guide including the WF-007/WF-008 configuration and model safeguards on 9 December 2026. Both use adaptive mode and count UTF-8 guide-body bytes with LF line endings. They do not measure client prompts, tool schemas, skill catalogs, agent discovery metadata, total context, tokens, latency, cost or delivery quality.

| Target | Before (bytes) | After (bytes) |
| --- | ---: | ---: |
| Universal | 28,108 | 16,308 |
| Codex | 23,861 | 12,061 |
| Claude | 23,854 | 12,054 |
| Cursor | 16,781 | 8,604 |
| Gemini | 23,854 | 12,054 |
| Copilot | 23,896 | 12,096 |
| OpenCode | 23,868 | 12,068 |
| Windsurf | 28,136 | 16,336 |
| MCP | 0 | 0 |
| Antigravity | 23,854 | 12,054 |

The canonical guide consolidates repeated routing and coordination prose. Essential voice, scope, ownership, authorization, validation, accessibility, verification, evidence freshness, recovery, escalation and honest reviewer identity remain in the default instructions. Full specialist bodies retain their existing guidance and parser headings. Exact companion syntax comes from the installed skills; detailed role/command mapping and report examples live in the existing [companion review guide](../companion-review.md), loaded only when applicable.

Each installed front-door `hawkins` skill receives `reference/companion-review.md`, copied from that canonical page. Universal and MCP runtimes also receive `.hawkins/reference/companion-review.md`. The copy points its setup link at the adjacent `setup.md`, so installed references resolve independently of the source checkout. Global/bootstrap installs retain a full `reference/AGENTS.md`; the plugin retains the canonical guide and companion document. If a host cannot read references, the self-contained safety rules still apply and it must disclose unverified details.

Six adapters continue to put a project-relative native-profile path where specialist bodies would otherwise repeat. Universal, Windsurf and shared-root multi-host installs retain the full specialist guide. Cursor keeps a separate specialist rule; MCP generates no project-wide instruction file. Loading an on-demand document or specialist adds context again; only the default guide bodies in the table are smaller.

`python -B -m unittest discover -s tests -p test_context.py -v` checks all seven profile bodies across voice modes and reconstructs each guide against canonical text. It also checks mixed-host guides, on-demand references across project/bootstrap/global/runtime paths and essential safety text. `test_host_contract.py` checks native read-only controls and installer behavior; generated payload drift is checked separately with `python -B scripts/build_plugin.py --check`.

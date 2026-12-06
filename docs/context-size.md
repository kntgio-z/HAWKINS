# Generated instruction size

Run `python -m core.context_sizes` from the checkout to measure each adapter separately. The table compares the generated project guide at revision `8047561` with the guide after deferring duplicate specialist instructions. Both measurements use adaptive mode and count UTF-8 bytes with LF line endings. Client prompts, tool schemas, skill catalog descriptions and agent discovery metadata are outside this measure. Actual token usage depends on the client and tokenizer.

| Target | Before (bytes) | After (bytes) |
| --- | ---: | ---: |
| Universal | 21,326 | 21,326 |
| Codex | 21,326 | 17,079 |
| Claude | 21,326 | 17,072 |
| Cursor | 10,225 | 10,225 |
| Gemini | 21,326 | 17,072 |
| Copilot | 21,326 | 17,114 |
| OpenCode | 21,326 | 17,086 |
| Windsurf | 21,354 | 21,354 |
| MCP | 0 | 0 |
| Antigravity | 21,326 | 17,016 |
| Codex marketplace | 0 | 0 |

Six adapters put the project-relative path to each native profile where its specialist instructions used to appear. Select the role or read that file when the task calls for it. The lead still receives the routing table, shared rules, voice policy and handoff instructions. Universal and Windsurf retain the full guide. Cursor already has a separate specialist rule. MCP and the Codex marketplace generate no project-wide instruction file. When multiple selected targets share the root `AGENTS.md`, setup emits the full guide there so each host can use it.

Run `python -m unittest discover -s tests -p test_context.py -v` to check parity. The tests open all seven referenced profiles for each shortened guide in each voice mode, compare their bodies with the canonical instructions (including neutral-mode substitutions), then restore each body to the lead guide and compare the entire result with the original guide. They also check the shared root guide for mixed-target installs.

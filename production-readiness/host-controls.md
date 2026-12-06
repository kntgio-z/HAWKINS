# Generated host controls

The installer previews every target by default. Apply checks all planned paths for conflicts and redirection before writing. An explicit legacy upgrade also creates a backup beside the target project. Installing profiles does not configure machine-wide permissions. Review the active host's workspace, command approvals, network policy and connected tools before starting work.

| Target | File writes | Shell | External actions |
| --- | --- | --- | --- |
| universal | Project instructions. Host controls writes. | Host policy | Host approval |
| codex | Planning and security profiles request a read-only sandbox. Other roles inherit the session sandbox. | Session command policy | Session network and approval policy |
| claude | Planning and security receive Read, Grep and Glob only. Implementation roles also receive Edit and Write. | Bash available to implementation roles | Host permissions govern Bash and the lead's tools |
| cursor | Rules and agent instructions. Host controls writes. | Host policy | Host approval |
| gemini | Project guide and agent instructions. Host controls writes. | Host policy | Host approval |
| copilot | Repository and agent instructions. Host controls writes. | Host policy | Host approval |
| opencode | Profiles deny external_directory. Planning and security also deny edit and write. | Planning and security deny bash and task delegation. Other roles inherit host policy. | Host approvals govern network and additional tools. Shell commands require their own containment. |
| windsurf | Rule file. Host controls writes. | Host policy | Host approval |
| mcp | The example registers the local stdio server when enabled by the operator. Client tools retain their own permissions. | The example starts Python. Host controls execution. | Client and process permissions |
| antigravity | Plugin rules and agent instructions. Host controls writes. | Host policy | Host approval |
| codex-marketplace (packaging helper) | Marketplace metadata and skills. Installing through a marketplace inherits the session sandbox. | Session command policy | Session network and approval policy |

The workspace workflow CLI runs with the invoking process's permissions. Run it from the intended project root with trusted local checks. The universal and MCP bundles include `.hawkins/workflow.py`. For another host, run the checkout's `workflow.py` from the target project. A host limited to instructions can use the written phases and disclose manual verification. It cannot enforce persistent phase gates by itself.

The regression tests inspect generated configuration and exercise the local installer. Enforcement by a running third-party host depends on its version and configuration.

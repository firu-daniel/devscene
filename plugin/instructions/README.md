# instructions/

These are the instructions the `branch-*` commands and the orchestrating agents load.

How the files fit together:

- A **core** (`*_core.md`) carries a flow, whatever the mode.
- A **fork** adapts a core to supervised or semi-autonomous operation and states only what the mode changes. An autonomous flow has none: the flow host takes its steps.
- `plugin/instructions/mode_contract.md` says how a core and a fork compose.
- The other files are single flows, and shared modules that several flows point at, such as the unit loop (`plugin/instructions/unit_loop_core.md`) and the flow-progress ledger (`plugin/instructions/autonomous_pause_and_ledger.md`).

Two files belong to no branch flow:

- `plugin/instructions/mention_reading.md` is loaded by the `read-mention` command, which `remote-run.sh control` runs on GitHub Actions.
- `plugin/instructions/task_prompt_writing.md` is loaded by the `write-task-prompt` command, before a run exists.

A path under `<scripts_dir>/` names a script that `npx devscene init` writes into the repository that uses the harness, so you will not find it in the plugin.

Where to read more:

- `docs/instruction-files.md` — read it before editing one of these files; it lists who cites what.
- `plugin/agents/README.txt` — the agents these instructions dispatch.
- `plugin/commands/README.txt` — the slash commands that load them.
- `plugin/hooks/README.md` — the guard hooks.

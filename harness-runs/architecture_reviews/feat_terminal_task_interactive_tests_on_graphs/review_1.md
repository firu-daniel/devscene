# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **Task 6 departs from two child-process rules and names only one** — `task_6_plan.md`. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` has a child process started *"as one fixed argument vector with no shell"*, while Task 6 runs the configured command *"by `bash -c` from the checkout's root"*. The other departure, running the run copy's command, is stated in the task and licensed by the task prompt's 2026-12-01 and 2026-12-09 decisions. Have the docstring bullet cover the shell too: `commands.devServer` is an adopter's command line, run as configured, so this one start uses a shell; every other child stays a fixed vector. The conventions sentences this makes stale (*"with no shell"*, and *"The one exception is an unsandboxed gate round"* under `## Errors`) belong in the task's `corpus_staleness` report, since the story leaves those documents unedited.
2. **`docs/development.md` lists every graph gate 3 validates, and no task adds the new one** — `task_30_plan.md`, and row 28 of the story index's scope register, which marks the file `no-change`. The paragraph on legs `3g` and `3h` names each graph under `cli/templates/scripts/flows/` that `npm run validate:graphscene-schema` reads, `task_run_gates.graph.json` among them. Task 30 adds the new graph to that script, so the list becomes incomplete. Add `docs/development.md` to Task 30's Targets and correct the row.

## Nice to Have
1. **A second process-table reader** — `task_5_plan.md`. `host/gate_round.py` already has `PROCESS_TABLE_ARGV` and its reader, with the columns `pid=,pgid=,args=`. Task 5 needs `ppid=` and `lstart=`, so a second vector is justified. Have the new module's docstring name the existing reader and say why it does not serve.

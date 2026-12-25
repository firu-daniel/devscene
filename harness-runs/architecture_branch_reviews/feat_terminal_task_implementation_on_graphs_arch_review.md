# Architecture review — feat_terminal_task_implementation_on_graphs

## Context

Branch `feat_terminal_task_implementation_on_graphs`, reviewed 2026-12-25 against `origin/dev`: the 63 changed files that move a typed task run's implementation onto the `task_implementation` graph, in the `cli`, `plugin`, `devscene-flow-host` and `general` layers. 31 run-artifact files excluded from the reviewed diff. The review was made by reading the diff; no test, lint or type check was run. The architecture holds. The new flow-host modules (`host/task_files.py`, `host/set_aside.py`, `host/terminal_loop.py`, `host/screened_prompt.py`) apply harness rules over the records, so they belong in `host`; they import only `host`, `records`, `graphscene`'s public names and the standard library, and `commands/terminal_run.py` keeps only the table choice and the rendering. The commit wrapper is still reached only through `host/commit_points.py`, and leaving the user's files out of a commit is decided in the flow host and carried out by the wrapper through `--leave-out`. The shipped scripts and this repository's own copies hold the same text, the new flag has its `cli/test/` cases, each new flow-host module has a suite, and the plugin's autonomous fork still binds every name while starting its core at Phase A1.5. Two conventions documents, `.claude/context/devscene-flow-host.md` and `.claude/context/plugin.md`, still say that the flow host drives a typed task run only up to its committed plan; the plan's scope register (row 38) leaves them to `corpus_staleness`, so this is recorded here and is not a finding.

## Phase 2 Readiness — Ordered Fix List

No findings.

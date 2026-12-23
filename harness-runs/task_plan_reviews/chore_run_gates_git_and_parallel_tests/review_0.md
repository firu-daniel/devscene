# Task plan review — round 0

verdict: PASS
review_mode: full

## Should Fix
- **`task_5_plan.md` — "the one exception" is not the only one.** The bullet says to name "the one exception", the empty-`PATH` watcher case in `cli/test/outer-loop-scripts.test.mjs`. A second case also reaches Apple's shim on a Mac: *"a shell with no PATH is warned, and told what the installed unit carries"* in `cli/test/daemon.test.mjs` runs the CLI with `PATH: undefined`, and its doc comment says the CLI's own `git` then resolves through the system default directories. Name both, or describe the class: cases that empty or unset `PATH` on purpose. The index's `## Context` ("One known exception") carries the same count.
- **`task_5_plan.md` — say which part of the round uses the real `git`.** `run-test-suite.sh` runs `commands.typecheck` before `scripts/run-gates.sh`. `scripts/typecheck.sh` and `scripts/check-shell-parse.sh` call `git` there, before `gg_use_real_git` has run. `task_3_plan.md` rightly leaves the starting wrappers unchanged, but the documentation should limit its statement to the gates `scripts/run-gates.sh` runs, not the whole round.
- **`chore_run_gates_git_and_parallel_tests_story_plan.md`, `## Context` — task-level detail.** The "One known exception" paragraph describes one test case, and "Parallel runner" describes Task 6's dependency group. Both belong in the owning task files; `task_5_plan.md` and `task_6_plan.md` already carry most of it. The section is within the 500-word cap.

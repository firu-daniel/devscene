### Task 2 — Tell the user's edits of a round's planning files from the run's

**Goal:** Know which uncommitted files of a user-review round's fix planning are the user's own, before the run commits one or puts one back to `HEAD`.

**Why.** The round's commits stage whole files and folders, the lessons ledger among them. Before each run of the fix plan's writer, `restore_writer_files` also puts the plan, its notes and `lessons.md` back to `HEAD`. A headless run owns its working copy. In a terminal the user works in the same checkout.

**Depends on:** Task 1: `host/run_files.py` with `RunFiles(flow, directory, commit_paths, node_paths)`, `read_start`, `users_files`, `users_files_under` and `vouch`, and the shared part of the guard.

**Where this task stops.** It builds the judgement and the guard, and gives the list of the writer's files its one owner in `host/fix_plan_dispatch.py`. Nothing else in that module changes here: Task 5 changes `FixPlanExecutor`. Task 3 uses it for the commits made after a walk stopped. Task 5 uses it before a writer goes out. Task 6 reads the start value, puts the guard in place and calls `vouch`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_files.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_dispatch.py`
- `devscene-flow-host/tests/test_fix_plan_files.py` (new)
- `devscene-flow-host/tests/test_fix_plan_dispatch.py`

**Work:**

- [ ] `fix_plan_run_files(graph, state_dir, branch, review_round) -> RunFiles`, over the graph bound to the round (`host/fix_plan_graph.py` → `bind_review_round`), with the record directory `fix_plan_files`. Its kinds hold what each commit stages, as `unit-commit-lib.sh` → `ucl_artifact` lists it: `lessons`, `fix-plan-round`, `fix-plan-round-partial` and `fix-plan`. The `fix-plan` kind leaves out the review file, which the screen covers (Task 4).
- [ ] Its nodes: `fix_plan_writer` writes the plan index, the per-finding folder, the round's `fix_plan_<N>_*` files in the revisions folder and `lessons.md`; each gate writes its own findings folder of the round. The files a restore puts back get one owner: `writer_files(graph, repo_root, state_dir, branch, review_round) -> tuple[str, ...]` in `host/fix_plan_dispatch.py`, repo-relative, taken out of `restore_writer_files` as it computes them today (the index, the per-finding folder, the round's `fix_plan_<N>_*` names on disk and at `HEAD`, and `LESSONS_PATH`). `restore_writer_files` passes its result to `restore_to_head`, with no change of behaviour. `fix_plan_files.py` imports the function and computes no such list; `fix_plan_dispatch.py` never imports `fix_plan_files.py`, so there is no import cycle. Update the docstring of `fix_plan_dispatch.py`.
- [ ] `read_fix_plan_start(walker, …) -> RunStart`: as `read_start`, with one more rule. Where another route moved the walk and `host/fix_plan_entry.py` → `interrupted_paths` is `()` for the saved walk, that route had committed everything, so the situation is `unknown` and every changed file is the user's. The files the record names as the user's stay theirs.
- [ ] `GuardedFixPlanFunctions(inner, start, …)`, a `FunctionHost`. Before `commit_lessons`, `commit_fix_plan_draft`, `commit_fix_plan_round` and `commit_fix_plan` it asks for the user's files of that function's kind. With any, the answer is `Failed("agent", …)` with `USERS_FILES_CAUSE`, and the inner function is not run. A check that raises is a `Failed` naming the cause. `push_branch` passes through.
- [ ] Before `commit_fix_plan` the guard also calls a `before_final_commit` callable its caller gives, and lets an exception of it pass. Task 6 gives it Task 4's check, because that commit stages the review file.

**Verification:**

- `test_fix_plan_files.py`: per kind and per node, a file of the user's and one of the run's, for round 1 and round 2, whose names carry the round's suffix.
- `test_fix_plan_dispatch.py`, for round 1 and round 2: `writer_files(…)` as a literal, with one `fix_plan_<N>_*` file only on disk, one only at `HEAD` and one of the other round, which is not named. With every one of those files changed, `restore_writer_files` returns exactly the named ones to `HEAD`. The existing cases pass unchanged.
- The user's line in `lessons.md`: theirs while the gates are out, the run's while the writer is out or taken, and theirs after a headless run that stopped at a question, at the limit or with a finished plan.
- After a headless run that was killed with its writer out, every file is the run's but those the record names as the user's.
- The guard refuses each of the four functions with the literal text and runs nothing. An exception of `before_final_commit` passes and nothing is committed.
- One case sources `cli/templates/scripts/lib/unit-commit-lib.sh` read-only and compares `ucl_artifact`'s paths for the four kinds with the table. The review file is the one stated difference.

**Deviations from plan:**

- `fix_plan_run_files` also takes `repo_root`: `fix_plan_run_files(graph, repo_root, state_dir, branch, review_round)`. `writer_files`, which it must call, reads the disk and `HEAD`.
- `writer_files` names the round's notes one by one, as they are at that moment, so a `RunFiles` built at the start of a call misses a file written later in it, the answers record among them. `GuardedFixPlanFunctions` therefore takes the graph and builds the `RunFiles` at each check. Task 6 must build it anew for each `vouch` and each `users_files`.
- **Assumption:** the guard asks for the user's files first and calls `before_final_commit` after it, right before the commit. The plan gives no order, and swapping the two is a local change.

### Task 2 — Tell the user's edits of a round's planning files from the run's

**Goal:** Know which uncommitted files of a user-review round's fix planning are the user's own, before the run commits one or puts one back to `HEAD`.

**Why.** The round's commits stage whole files and folders, the lessons ledger among them. Before each run of the fix plan's writer, `restore_writer_files` also puts the plan, its notes and `lessons.md` back to `HEAD`. A headless run owns its working copy. In a terminal the user works in the same checkout.

**Depends on:** Task 1: `host/run_files.py` with `RunFiles(flow, directory, commit_paths, node_paths)`, `read_start`, `users_files`, `users_files_under` and `vouch`, and the shared part of the guard.

**Where this task stops.** It builds the judgement and the guard. Task 3 uses it for the commits made after a walk stopped. Task 5 uses it before a writer goes out. Task 6 reads the start value, puts the guard in place and calls `vouch`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_files.py` (new)
- `devscene-flow-host/tests/test_fix_plan_files.py` (new)

**Work:**

- [ ] `fix_plan_run_files(graph, state_dir, branch, review_round) -> RunFiles`, over the graph bound to the round (`host/fix_plan_graph.py` → `bind_review_round`), with the record directory `fix_plan_files`. Its kinds hold what each commit stages, as `unit-commit-lib.sh` → `ucl_artifact` lists it: `lessons`, `fix-plan-round`, `fix-plan-round-partial` and `fix-plan`. The `fix-plan` kind leaves out the review file, which the screen covers (Task 4).
- [ ] Its nodes: `fix_plan_writer` writes the plan index, the per-finding folder, the round's `fix_plan_<N>_*` files in the revisions folder and `lessons.md`; each gate writes its own findings folder of the round. `writer_files(…)` names the files `host/fix_plan_dispatch.py` → `restore_writer_files` puts back, from one shared list, so that the two cannot differ.
- [ ] `read_fix_plan_start(walker, …) -> RunStart`: as `read_start`, with one more rule. Where another route moved the walk and `host/fix_plan_entry.py` → `interrupted_paths` is `()` for the saved walk, that route had committed everything, so the situation is `unknown` and every changed file is the user's. The files the record names as the user's stay theirs.
- [ ] `GuardedFixPlanFunctions(inner, start, …)`, a `FunctionHost`. Before `commit_lessons`, `commit_fix_plan_draft`, `commit_fix_plan_round` and `commit_fix_plan` it asks for the user's files of that function's kind. With any, the answer is `Failed("agent", …)` with `USERS_FILES_CAUSE`, and the inner function is not run. A check that raises is a `Failed` naming the cause. `push_branch` passes through.
- [ ] Before `commit_fix_plan` the guard also calls a `before_final_commit` callable its caller gives, and lets an exception of it pass. Task 6 gives it Task 4's check, because that commit stages the review file.

**Verification:**

- `test_fix_plan_files.py`: per kind and per node, a file of the user's and one of the run's, for round 1 and round 2, whose names carry the round's suffix.
- The user's line in `lessons.md`: theirs while the gates are out, the run's while the writer is out or taken, and theirs after a headless run that stopped at a question, at the limit or with a finished plan.
- After a headless run that was killed with its writer out, every file is the run's but those the record names as the user's.
- The guard refuses each of the four functions with the literal text and runs nothing. An exception of `before_final_commit` passes and nothing is committed.
- One case sources `cli/templates/scripts/lib/unit-commit-lib.sh` read-only and compares `ucl_artifact`'s paths for the four kinds with the table. The review file is the one stated difference.

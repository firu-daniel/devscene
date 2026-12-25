### Task 3 — Tell the user's edits of the plan files from the run's

**Goal:** Know, before any planning commit, which uncommitted plan and review files the run did not write, so that a run typed in the user's own checkout asks about them instead of committing them.

**Why.** The planning commits stage whole files and folders: the story index, the task files, the review folders and the revision notes. A headless run owns its working copy. In a terminal the user works in the same checkout and may have edited one of those files.

**Where this task stops.** It builds the store, the judgement and the guard. Task 4 uses the judgement for the commits made after a walk stops. Task 5 reads the start value, puts the guard before the planning functions and calls `vouch`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py`
- `devscene-flow-host/src/devscene_flow_host/host/closing_observations.py`
- `devscene-flow-host/src/devscene_flow_host/host/planning_files.py` (new)
- `devscene-flow-host/tests/test_branch_artifacts.py`
- `devscene-flow-host/tests/test_planning_files.py` (new)

**Work:**

- [ ] `branch_artifacts.py` gains five `Final`s in its `{state_dir}`/`{branch}` form: `TASK_PLANS_FOLDER` (`{state_dir}/task_plans/{branch}/`), `TASK_PLAN_REVIEWS` (`{state_dir}/task_plan_reviews/{branch}/`), `PARITY_PLAN_REVIEWS` (`{state_dir}/business_parity_reviews/{branch}/`), `ARCHITECTURE_PLAN_REVIEWS` (`{state_dir}/architecture_reviews/{branch}/`) and `UI_TEST_PLAN_REVIEWS` (`{state_dir}/ui_test_plan_reviews/{branch}/`). Its docstring says they are the paths `plugin/instructions/task_plan_writing_instructions_core.md` names. `closing_observations.py` imports the four review folders in place of its own literals; its behaviour does not change.
- [ ] Two tables in `planning_files.py`, built only from names imported from `branch_artifacts.py`. `PLANNING_COMMIT_PATHS` gives per commit kind what its commit stages, as `unit-commit-lib.sh` → `ucl_artifact` lists it. `plan-round` and `plan-round-partial`: `STORY_PATH`, `TASK_PLANS_FOLDER`, `TASK_PLAN_REVIEWS`, `PARITY_PLAN_REVIEWS`, `ARCHITECTURE_PLAN_REVIEWS`, `PLAN_REVISIONS_FOLDER`. `task-plan`: those and `UI_TEST_PLAN_REVIEWS`. `ui-test-plan`: `UI_TEST_INDEX` and `UI_TEST_FILES_TEMPLATE`. The second table gives what each dispatch node writes: `plan_writer` the story index, the task files and the revision notes; each gate and `ui_review` its own review folder; `ui_writer` the UI-test index and folder.
- [ ] `PlanningFilesStore`: one JSON record per branch at `<stateDir>/.flow_walker_state/planning_files/<quote(branch)>.json`, written whole under `RefusalStore`'s lock, as `RevisionFindingsStore` writes its own. It holds `files`, the SHA-256 of each uncommitted planning file the run vouches for; `users`, the uncommitted planning files judged the user's; `out`, the nodes whose agents were handed out last; and `walk`, the digest of the saved planning walk. A missing or unreadable record is `None`.
- [ ] The judgement, in two parts, so that the call's own steps, which move the saved walk, never change it:
  - `read_planning_start(repo_root, state_dir, branch) -> PlanningStart`, frozen, holds the record and one of three situations. `recorded`: there is a record, and its `walk` is the saved walk's digest or no walk is saved. `other_route`: a walk is saved, and there is no record or its `walk` is another digest, so another route went on in between. `unknown`: neither a record nor a saved walk. It is the only function here that reads the walk to judge by it. The caller reads it before the walk is started or continued.
  - `users_planning_files(repo_root, state_dir, branch, start, *, kind, taken) -> tuple[str, ...]`: of the files under `kind`'s paths that `uncommitted_changes` lists and that differ from `HEAD`, those that are the user's. `recorded`: a file in the record's `users` is the user's, whoever writes it since; any other is the run's when its digest is recorded, or when a node of the record's `out` or of `taken` writes it, and else the user's. `other_route`: every file is the run's. `unknown`: every file is the user's.
  - `vouch(repo_root, state_dir, branch, start, *, out, taken) -> None` writes the record anew from that same judgement over the paths of every kind: `users` the user's files, `files` the digests of the others, `out` as given, and `walk` the saved walk's digest at that moment. `start` itself never changes, so what is asked after `vouch` in the same pass gets the same answer. A later `read_planning_start`, in the same call or the next, finds `recorded` with that judgement carried in the record, as long as nothing else moved the walk.
- [ ] `GuardedPlanningFunctions(inner, start, …)`, a `FunctionHost`: before `commit_plan_round`, `commit_ui_test_plan` and `commit_task_plan` it asks `users_planning_files` with that `start` for that function's kind. With any file named, the answer is `Failed("agent", …)`, the inner function is not run, and the text is *"you have uncommitted changes in files this run would commit: <paths>. Commit them or move them away, then answer."* A check that raises is a `Failed` naming the cause. Every other function passes through. The module docstring states the rule and what cannot be told apart and counts as the run's: an edit of a file its agent is writing at that moment, one made between a killed call and the next, and one made while a headless run had the branch. Deliberately not covered: a hand edit of the flow-progress ledger, which is the run's own record and whose documented repair is such an edit; the run's own drafts after a changed graph discarded the walk of a headless run, which are asked about once; and a file of the user's that they committed while its agent was out and the agent then changed, which is asked about once more.

**Deviations from plan:**

- **Assumption:** a deleted planning file the run vouches for is recorded in `files` as `absent`, since it has no SHA-256. Reversible: the record is an aid the next `vouch` rewrites.
- **Assumption:** the elided arguments of `GuardedPlanningFunctions(inner, start, …)` are the keywords `repo_root`, `main_repo`, `state_dir`, `branch`, `home` and `taken`. `main_repo` and `home` take machine paths out of a raised check's cause, as `GuardedCatalogFunctions` does, because that text reaches a committed question. `taken` is read at each call, so the caller may pass a set it still adds to. Reversible: no caller exists before Task 5.

**Verification:**

- `test_planning_files.py`, one case per line of the judgement: a recorded digest, an `out` node's file, a `taken` node's file, a story index edited while only the gates are out, a record of another walk, no record beside a saved walk, a record with no saved walk, neither of the two, an untracked hand-written story index, and a deleted file.
- The walk moves between the start of the call and the guard: with a `recorded` start, the story index edited and the saved walk then rewritten, the guard still refuses `commit_plan_round`, and `vouch` still puts the index in `users`. With an `unknown` start and a walk saved afterwards, a hand-written story index is still the user's.
- A hand-written story index stays the user's in the next call, after `plan_writer` was handed out and taken, and is no longer named once it is committed.
- The guard refuses each of the three functions with the literal text, runs nothing, and passes `push_branch` and `flip_ledger` through.
- One case sources `cli/templates/scripts/lib/unit-commit-lib.sh` read-only, calls `ucl_artifact` for the four kinds and compares its paths with `PLANNING_COMMIT_PATHS`, so the copy cannot drift.
- `test_branch_artifacts.py`: the five new names against their literal values, and `closing_observations.PLAN_REVIEW_FOLDERS` holding the four review-folder objects.

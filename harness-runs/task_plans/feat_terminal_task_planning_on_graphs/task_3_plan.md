### Task 3 — Tell the user's edits of the plan files from the run's

**Goal:** Know, before any planning commit, which uncommitted plan and review files the run did not write, so that a run typed in the user's own checkout asks about them instead of committing them.

**Why.** The planning commits stage whole files and folders: the story index, the task files, the review folders and the revision notes. A headless run owns its working copy. In a terminal the user works in the same checkout and may have edited one of those files.

**Where this task stops.** It builds the store, the judgement and the guard. Task 4 uses the judgement for the commits made after a walk stops, and Task 5 puts the guard before the planning functions.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/planning_files.py` (new)
- `devscene-flow-host/tests/test_planning_files.py` (new)

**Work:**

- [ ] `PLANNING_COMMIT_PATHS`: per commit kind the path templates its commit stages, as `unit-commit-lib.sh` → `ucl_artifact` lists them. `plan-round` and `plan-round-partial`: `story_plans/{branch}_story_plan.md`, `task_plans/{branch}/`, `task_plan_reviews/{branch}/`, `business_parity_reviews/{branch}/`, `architecture_reviews/{branch}/`, `plan_revisions/{branch}/`. `task-plan`: those and `ui_test_plan_reviews/{branch}/`. `ui-test-plan`: `ui_test_plans/{branch}_ui_test_plan.md` and `ui_test_plans/{branch}/`. A second table gives what each dispatch node writes: `plan_writer` the story index, the task files and the revision notes; each gate and `ui_review` its own review folder; `ui_writer` the UI-test index and folder.
- [ ] `PlanningFilesStore`: one JSON record per branch at `<stateDir>/.flow_walker_state/planning_files/<quote(branch)>.json`, written whole under `RefusalStore`'s lock, as `RevisionFindingsStore` writes its own. It holds `files`, the SHA-256 of each uncommitted planning file the run vouches for; `out`, the nodes whose agents were handed out last; and `walk`, the digest of the saved planning walk. A missing or unreadable record is `None`.
- [ ] `users_planning_files(repo_root, state_dir, branch, *, kind, taken) -> tuple[str, ...]`: of the files under `kind`'s paths that `uncommitted_changes` lists and that differ from `HEAD`, those that are the user's. With a record whose `walk` is the saved walk's digest, a file is the run's when its digest is recorded, or when a node of `out` or `taken` writes it. With a record of another walk, or none beside a saved walk, another route went on in between and every file is the run's. With neither a record nor a saved walk, every file is the user's. `vouch(...)` writes the record anew from the same judgement and never vouches for a file it judged the user's.
- [ ] `GuardedPlanningFunctions(inner, …)`, a `FunctionHost`: before `commit_plan_round`, `commit_ui_test_plan` and `commit_task_plan` it asks `users_planning_files` for that function's kind. With any file named, the answer is `Failed("agent", …)`, the inner function is not run, and the text is *"you have uncommitted changes in files this run would commit: <paths>. Commit them or move them away, then answer."* A check that raises is a `Failed` naming the cause. Every other function passes through.
- [ ] The module docstring states the rule and what cannot be told apart and counts as the run's: an edit of a file its agent is writing at that moment, one made between a killed call and the next, and one made while a headless run had the branch. Deliberately not covered: a hand edit of the flow-progress ledger, which is the run's own record and whose documented repair is such an edit; and the run's own drafts after a changed graph discarded the walk of a headless run, which are asked about once.

**Verification:**

- `test_planning_files.py`, one case per line of the judgement: a recorded digest, an `out` node's file, a story index edited while only the gates are out, a record of another walk, no record beside a saved walk, neither of the two, an untracked hand-written story index, and a deleted file.
- The guard refuses each of the three functions with the literal text, runs nothing, and passes `push_branch` and `flip_ledger` through.
- One case sources `cli/templates/scripts/lib/unit-commit-lib.sh` read-only, calls `ucl_artifact` for the four kinds and compares its paths with `PLANNING_COMMIT_PATHS`, so the copy cannot drift.

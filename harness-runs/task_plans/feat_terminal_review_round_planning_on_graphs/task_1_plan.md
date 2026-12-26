### Task 1 — Take the judgement of the user's files out of the task planning module

**Goal:** Put the part of `host/planning_files.py` that has nothing to do with task planning into a module of its own, so that a second row can tell the user's uncommitted files from the run's by the same rule.

**Where this task stops.** It moves code and changes no behaviour. Task 2 is the second user of the new module. `host/planning_files.py` keeps every public name its callers import (`read_planning_start`, `users_planning_files`, `vouch`, `GuardedPlanningFunctions`, `PlanningStart`, `PLANNING_COMMIT_PATHS`, `USERS_FILES_CAUSE`, `UNCHECKED_FILES_CAUSE`), with the signatures they have today.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_files.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/planning_files.py`
- `devscene-flow-host/tests/test_run_files.py` (new)
- `devscene-flow-host/tests/test_planning_files.py`

**Work:**

- [ ] `run_files.py` holds a frozen `RunFiles`: the walk's `flow`, the record's directory name under `.flow_walker_state/`, `commit_paths` (commit kind to repo-relative paths, already filled for one branch) and `node_paths` (dispatch node to the paths its agent writes). It also holds the record with its store, the start value with its three situations `recorded`, `other_route` and `unknown`, the judgement and `vouch`, each taking a `RunFiles`.
- [ ] The module's functions: `read_start(files, repo_root, state_dir, branch) -> RunStart`, `users_files(files, repo_root, state_dir, branch, start, *, kind, taken) -> tuple[str, ...]` and `vouch(files, repo_root, state_dir, branch, start, *, out, taken) -> None`. A fourth, `users_files_under(files, repo_root, state_dir, branch, start, *, paths, taken)`, judges any given paths by the same rule; Task 2 needs it for the files a writer's restore puts back.
- [ ] The guard's shared part moves too: a function that asks for the user's files and gives the refusal text or `None`, with the machine paths taken out of a raised check's cause.
- [ ] `planning_files.py` keeps its two path tables and calls the new module. Its record stays at `.flow_walker_state/planning_files/<quote(branch)>.json` with the same JSON keys, so a record an earlier version wrote is still read.
- [ ] The rule and the list of what cannot be told apart move to `run_files.py`'s docstring. `planning_files.py`'s docstring keeps what is particular to planning and names the other module for the rest.

**Verification:**

- `test_planning_files.py` passes with its expected values unchanged. Only an import of a private name that moved may be edited there.
- `test_run_files.py`: the three situations and the judgement over a `RunFiles` with two made-up kinds and nodes; `users_files_under` over a path no kind holds; a record of one directory never read through another.
- No name in `run_files.py` mentions a plan, a story or a task.

**Deviations from plan:**

- The `test_planning_files.py` bullet was not run: this task did not edit that file, so its run is deferred to the Run gates phase. The claim rests on reading the moved code against the old and on `mypy` over `tests`.
- `PlanningFiles`, `PlanningFilesStore` and `planning_files_path` also stay in `planning_files.py`, over the new module, because `test_planning_files.py` imports them and only an import of a private name may change there.
- `UNCHECKED_FILES_CAUSE` stays in `planning_files.py`, because its text names the plan files. The shared guard function takes it as an argument.
- The docstring of `test_planning_files.py` still says that `host/planning_files.py` lists the edits that cannot be told apart. The list is now in `host/run_files.py`, which `planning_files.py` names. The line was left, because this task allows only an import edit in that file.

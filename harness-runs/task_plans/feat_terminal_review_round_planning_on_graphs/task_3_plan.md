### Task 3 — Keep the commits after a stopped fix planning off the user's edits

**Goal:** When fix planning stops at a pause, an overload, the round limit or a held reviewer, a save that would take a file of the user's is left out, and the run says so.

**Depends on:** Task 2, whose judgement answers, per commit kind, which uncommitted files are the user's. This task takes it as a callable and imports nothing from that module.

**Where this task stops.** Task 6 passes the callable. A headless run passes none and behaves as before.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_exits.py`
- `devscene-flow-host/tests/test_fix_plan_exits.py`

**Work:**

- [ ] `act_on_fix_plan_exit` takes `users_files: Callable[[str], tuple[str, ...]] | None = None`. With it, `_save_round` asks for the kind it is about to commit, `fix-plan-round` or `fix-plan-round-partial`. With any file named it commits nothing and narrates `run_exits.NOT_COMMITTED_LINE` with the paths, as `host/run_exits.py` does for the task plan. The files stay on disk for the next commit of the round.
- [ ] A left-out save is no refused one: it adds no `silent-failure` observation, and the halt or the park goes on. What the callable raises propagates.
- [ ] The pending calls `_run_calls` makes on a halt go through the `functions` it is given, so the guard of Task 2 covers them. Its parameter takes any `FunctionHost`, and a `Failed` from it is narrated as not saved, as today.
- [ ] Update the module docstring with the rule and with who gives the callable.

**Verification:**

- `test_fix_plan_exits.py`: a pause while the gates are out, the round limit, and a gate's blocker, each with a file of the user's under the round's paths: no commit, the literal line, and the same stop kind and park as without the file.
- The same three without a file of the user's, and with no callable, commit as before.
- The existing cases of the file pass unchanged.

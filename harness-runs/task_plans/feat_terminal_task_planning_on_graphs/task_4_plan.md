### Task 4 — Keep the commits after a stopped walk off the user's edits

**Goal:** `act_on_exit` makes two commits of its own once a planning walk has stopped: the partial round before a pause, and the last round at the revision cap. In a terminal neither may take a file the user changed.

**Depends on:** Task 3, whose `users_planning_files(repo_root, state_dir, branch, start, *, kind, taken)` returns the user's files under a commit kind's paths, `()` when there are none. `start` is Task 3's `PlanningStart`, which Task 5 reads before the walk moves and binds into the callable below; this module never reads one.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_exits.py`
- `devscene-flow-host/tests/test_run_exits.py`

**Work:**

- [ ] `act_on_exit` takes `users_files: Callable[[str], tuple[str, ...]] | None = None`, asked with the commit kind, `plan-round-partial` or `plan-round`. The caller binds it over `users_planning_files`; Task 5 does so in a terminal only.
- [ ] Before `_partial`'s commit and before the `commit_round` of a capped round, a non-empty answer skips that commit and narrates `not committed: you have uncommitted changes in <paths>`. The pause files and the park are written as they are today, and the skipped files stay on disk for the round's next commit.
- [ ] Without `users_files`, every commit, narration and observation stays byte for byte what it is. Add the rule to the docstring.

**Verification:**

- `test_run_exits.py`: a pause, an overload pause and a cap, each with a user's file named: no wrapper call, the literal narration, and the pause files or the question present. Each again with `()`: the wrapper call it makes today.
- The existing cases of the file pass unchanged.

**Deviations from plan:**

- **Assumption:** a capped round whose commit is skipped still clears the kept revision findings, as `commit_round` does after its commit, because the round is closed either way. Reversible: one call in `_capped_round`.
- **Assumption:** an exception `users_files` raises propagates, so no commit is made and no pause file or park is written; the plan names no other behaviour. Reversible: one call site, `_holds_users_files`, and no caller before Task 5.

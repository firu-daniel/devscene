### Task 9 — Commit a passed test and tick `E` from the host

**Goal:** The flow host can make the two commits of the interactive tests it could not make so far: a passed test's, and the tick of the ledger entry `E`.

**What the commit wrapper takes.** `commit-on-branch.sh --repo <root> --unit ui_test_pass --plan <UI-test index> --id <N> --extra <file>` ticks test `N` in the index and commits the index with that file. Its subject is `chore: Mark UI test <N> passing for <branch>`. It takes no `--leave-out`, and exit `3` means that nothing was left to commit.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/tests/test_commit_points.py`

**Work:**

- [ ] `commit_test_pass(wrapper, worktree, *, plan, test, findings_file) -> CommitResult`: that call with no `--push`, since the graph pushes in a step of its own. It shares the module's child, its reading of the return block and its exit mapping. Its messages name `--unit ui_test_pass`.
- [ ] `flip_ledger_entry` takes `QA_ENTRY`, `E`, from `records/ledger.py`. The list in its `ValueError` and in the docstring names it.
- [ ] The case that expects a `ValueError` for `E` now uses an id that stays refused, such as `R4`, and one case flips `E`.
- [ ] Cases for `commit_test_pass`: the argument vector as a literal, exit `0`, exit `3`, and a refusal's message.

**Verification:**

- `R4` is still refused: a user-review round's session ticks it itself.
- `unit_landed_wrong_reason(result, word="Test", unit_id="3")` accepts the wrapper's `plan_flipped:` line for test 3, the already ticked form included.

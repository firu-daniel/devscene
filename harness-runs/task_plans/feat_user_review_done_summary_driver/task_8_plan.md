### Task 8 — Let `RunCompleteFunctions` finish a round and leave no modified summary behind

**Goal:** Make the task run's four completion functions work for a user-review round: they check the round's ledger, write the round's section, commit it with `R5` ticked or tick `R5` alone, and after a failure leave no summary modified or staged.

**Depends on:**

- Task 5: `check_completion(repo_root, state_dir, branch, *, engine=TASK_ENGINE)` and `TERMINAL_ENTRIES`, which maps `task` to `D` and `user_review` to `R5`, both in `host/completion_check.py`.
- Task 6: `write_summary(main_repo, worktree, branch, environ, *, verb=WRITE_VERB)` and `WRITE_ROUND_VERB` in `host/summary_script.py`; `flip_ledger_entry` and `PUSH_PROBLEMS` take `R5`.
- Task 7: `host/put_back.py` → `put_back_to_head(repo_root, rel) -> bool`, `False` where `HEAD` does not hold the file.

**Why a round needs a clean tree.** A round's setup row parks on any tracked file that differs from `HEAD`, a newly staged one included, on every launch. Once `R5` is ticked, a summary left modified or staged would park the next round. A task run has no such check.

**What must not change.** With the default engine, every outcome, log line, observation, wrapper call and leftover of a task run is as it is now: no existing case of the suite is edited except its header.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_complete_step.py`
- `devscene-flow-host/tests/test_run_complete_step.py`

**Work:**

- [ ] **The engine.** `RunCompleteFunctions.__init__` gains the keyword `engine: str = TASK_ENGINE`. From it come the terminal entry (`TERMINAL_ENTRIES[engine]`), used wherever the class names `RUN_COMPLETE_ENTRY` now: the `--flip`, `landed_wrong_reason`, `log_landed`, `report_push` and `tick_entry`; the check's `engine`; the script's verb; and the cost the two `silent-failure` observations carry, which for a round is *"the branch's run summary has no section for this round"*. An unknown engine is a `KeyError` at construction.
- [ ] **The clean tree, for a round only.** After `not_written` and after `not_committed`: the summary goes back through `put_back_to_head`; after a ref lock on a summary `HEAD` holds, the present extra wrapper call syncs the index; in every other case the path is unstaged through `host/docs_files.py` → `unstage(repo_root, [rel])`. A summary `HEAD` does not hold stays on disk untracked and is never deleted, so the next round adds its section below this one and commits both. A failure of any of it is `NOT_PUT_BACK_LINE` and changes no outcome. For a task run `_put_back_committed` and the order of calls stay as they are.
- [ ] **The docstring** states the keyword, what a round takes from it, the reason for the clean tree in one sentence, and that the class serves both the `task_run_complete` and `user_review_run_complete` graphs, whose function names are the same.
- [ ] **Tests for the round's calls**, each expected value a literal, `_Run` gaining the engine and a round ledger: a passed check is `complete`; an open `R5s` is `incomplete`, its detail naming it and not `R5`; the script is called `write-round feat_x`; the commit call carries `--flip R5` and the tick call `--entry R5`; a return block flipping `R5` is `committed`, one flipping `D` is `not_committed`; a summary equal to its bytes at `HEAD` is `nothing`.
- [ ] **Tests for the clean tree**, over a committed summary holding a task-run section: a failing script over an uncommitted section an earlier drive left, staged and not, answers `not_written`, and `git status --porcelain` is empty for the file; a refused commit and a lasting ref lock each leave it empty; with no summary at `HEAD`, a refused commit of a staged new file leaves the text on disk, reported `??`; a failed unstage is one `NOT_PUT_BACK_LINE`; and the observation's cost is the round's.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_complete_step.py` passes, with no existing case's expectation edited.
- `git grep -n "RUN_COMPLETE_ENTRY" -- devscene-flow-host/src/devscene_flow_host/host/run_complete_step.py` prints no line of code.

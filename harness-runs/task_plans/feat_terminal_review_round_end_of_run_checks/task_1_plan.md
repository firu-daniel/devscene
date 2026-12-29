### Task 1 — Record whether a round still owes its checks

**Goal:** `host/round_at_work.py` keeps a per-branch record that says, for one user-review round, whether its end-of-run checks are owed or have passed, and `round_is_finishing` goes by it. No route writes *owed* yet, so nothing a run does changes in this task.

**What is there.**

- `round_is_finishing(repo_root, state_dir, branch, graph, *, push_answered)` holds with `R5` resolved in `HEAD`'s ledger while the completion row's walk is saved at a function node, or while `push_answered` is true and no drive has recorded the round's end.
- `note_round_ended` records that end in `<stateDir>/.flow_walker_state/ended_rounds/<branch>.json` as the SHA-256 of `HEAD`'s ledger. `host/engine_run.py` → `_note_rounds_end` calls it at every hand-off with no entry open, before the checks run.
- That digest does not last. Each screened answer or review file adds a `- screened:` line to the ledger, and a fix may rewrite the ledger. A record that must hold across a question therefore needs another key.

**What later tasks build on.** Task 2 calls `note_checks_passed` from `end_drive`. Task 4 writes *owed* from the engine and stops the engine from recording *passed*. This task defines both functions and does neither.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/round_at_work.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_round_at_work.py`

**Work:**

- [ ] Replace the ended-round record with the checks record: `<repo_root>/<stateDir>/.flow_walker_state/round_checks/<quote(branch, safe="")>.json`, through `round_checks_path` and a `Final` directory name. It holds the first line of `HEAD`'s ledger, which names the branch and the round, and one of the two states `owed` and `passed`. It is written whole with `replace_file`, under `RefusalStore`'s lock.
- [ ] Add `note_checks_owed(repo_root: Path, state_dir: str, branch: str) -> None` and `note_checks_passed(repo_root: Path, state_dir: str, branch: str) -> None`. Each records its state for the round `HEAD`'s ledger names, and does nothing when `HEAD` holds no ledger or that ledger is no round's. Remove `note_round_ended`, `ended_round_path` and the digest helper.
- [ ] `round_is_finishing` keeps its signature and, with `R5` resolved in `HEAD`, holds in three cases: the walk is saved at a function node, as today; the record says `owed` for the round `HEAD`'s ledger names; or `push_answered` is true and the record does not say `passed` for that round. A record that is missing, cannot be decoded, holds another state or names another round counts as none.
- [ ] In `engine_run.py`, `_note_rounds_end` calls `note_checks_passed` where it called `note_round_ended`, so a hand-off still ends the wait as today. Task 4 changes that call. Correct the sentence of the module docstring that names the old function.
- [ ] State the rule in the docstring of `round_at_work.py`: why the key is the ledger's first line and not its digest; and, under what is deliberately not covered, that a branch created again under the same name in the same checkout can find the old branch's record, which costs one call at most.

**Verification:**

- `test_round_at_work.py`, one case for each distinct behaviour:
  - with `R5` resolved, `owed` for this round holds with the walk missing, at its end and unreadable;
  - `owed` still holds after a commit that adds a `- screened:` line to the ledger, and no longer after one that makes the ledger another round's;
  - `passed` ends the wait, also for an answered push, and a walk saved at a call still counts after it;
  - with `R5` open, `owed` decides nothing;
  - each malformed record counts as none;
  - neither function writes a file for a task run's ledger, or with no ledger at `HEAD`.
- The existing cases about the walk, an answered push and `waiting_round` keep what they prove, with the new names.
- `git grep -nE "note_round_ended|ended_round_path|ENDED_ROUNDS_DIRECTORY" -- devscene-flow-host/src devscene-flow-host/tests` finds nothing. `devscene-flow-host/README.md` still names them until Task 10.

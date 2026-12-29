### Task 10 — Document a round's checks in the flow host's README

**Goal:** `devscene-flow-host/README.md` says how a round typed in a terminal ends with the configured checks and until when a newer review file waits, and nowhere still says that it gets none.

**Depends on:** Tasks 1 to 4, whose module docstrings own the rules. The README cites them. The behaviour in short:

- A typed round's last call goes on to `end_drive` (`host/drive_end.py`), as a task run's does, with `users_checkout`, `own_changes` and `ends_round`.
- `<stateDir>/.flow_walker_state/round_checks/<percent-encoded branch>.json` (`host/round_at_work.py` → `round_checks_path`) holds the first line of the ledger and `owed` or `passed`. Both routes write it: `owed` before the completion row runs and at the hand-off, `passed` once every check has passed and nothing is held back from the push.
- While it says `owed`, `round_is_finishing` holds, and a typed `run` goes on with that round.
- At a typed round's end a fix record an older run left is dropped (`host/end_of_run_record.py` → `left_by_an_older_run`).

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A user-review round typed in a terminal.**: its opening paragraph; the end of **The rows.**; what a finished round typed again does; and an item on the end in the form of the task run's **The end.**, which it can cite for what is alike.
- [ ] In the same part, **Until when.** and **At its end** under **A newer review file**: the wait ends when the checks have passed. Say what a missing record means: a round finished in another checkout, or in a GitHub job, holds nothing up.
- [ ] **The user's changes and the round's closing files.** and **What it reuses** where they touch the checks: which leftovers are left out of the question, and that a newer review file that waits uncommitted is asked about.
- [ ] **A user-review round's completion.**: its item **The end.**, and **The end-of-run checks.**, which now hold on both routes with the difference that a typed round asks about the user's changes.
- [ ] The list of what the driver writes: replace the ended round's record with the checks record, and add the dropped older record to the end-of-run step's entry. In the `records` row of `## The layers`, name Task 2's `read_ledger_at_commit` and `CommittedLedger` beside the other readers of `records/ledger.py`. Then follow every other hit of the greps below.

**Verification:**

- `git grep -nE "ended_rounds|ended_round_path|note_round_ended" -- devscene-flow-host` finds nothing.
- `git grep -nE "[Nn]o end-of-run check|end_drive. never" -- devscene-flow-host/README.md` finds only sentences about the hand-over at `E`, about a docs catalog run that leaves an entry open, or about another case that still gets none.
- Every module, function and record path the changed text names exists in the source.

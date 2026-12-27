### Task 12 — Document the typed update in the flow host's README

**Goal:** `devscene-flow-host/README.md` describes how the package drives a typed round's UI-test plan update and what differs from a headless drive.

**Depends on:** Tasks 1 to 4 for the behaviour, and Task 11 for the header of `cli/templates/scripts/flow-walker.sh`, which this README cites.

**What to describe.**

- `run --engine user_review` and `returned` go from the last fix straight into the update, over `user_review_ui_test_plan`, and hand off at the first open entry after `RU`.
- Whose a plan file is: `host/open_ui_test_update.py` → `users_plan_changes`. A file of the user's is asked about before the writer goes out, in a question raised by `commit_update`. What a cut writer left is put back with a copy.
- The row is bound to the ledger's round, and a `run` goes on with that round while its update is under way, after an answered question too. So a newer review file waits until the first `run` after `RU` is resolved.
- Once `RU` is resolved, a typed run asks about nothing a later step left uncommitted.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A user-review round typed in a terminal.** and its list: the rows that run, what is handed out after the last fix, what is asked, and the four facts above.
- [ ] **A user-review round's UI-test plan update.**: the round it is bound to and what differs with a terminal. The headless text stays.
- [ ] `## The command line`: how far `run` and `returned` go on `user_review`, the entries `next:` can name in the table of actions, and what `observations` hands over.
- [ ] `## Differences from flow-walker.sh` → **Three more verbs.**: a round's extent, and the suites that pin the update.

**Verification:**

- `git grep -nE "implemented fixes|R3|its fixes" -- devscene-flow-host/README.md`: every hit agrees with the four facts above.
- Every module, symbol and heading the new text names exists.

### Task 14 — Document a round's typed docs phase in the flow host's README

**Goal:** `devscene-flow-host/README.md` says how `run` and `returned` drive a user-review round's documentation phase, and where the round is handed over.

**Depends on:** Tasks 1 to 5 for the behaviour, and Task 13 for the header of `flow-walker.sh`, which the README cites. The facts:

- The rows of a typed round run up to `REVIEW_DOCS_PHASE`. The hand-overs are at an open `R4` and at the first open entry after `R5d`.
- The docs row is given the ledger's round. A fresh `run` goes by that round while `R5d` is open in `HEAD`, with `R3`, `RU` and `RG` resolved.
- `require_screened_fixes` is asked before each agent of the row.
- The clean-up before `R5d` is resolved returns only what `runs_docs_changes` names. A headless round returns every modified documentation file.
- An answer about the switched-off phase counts only when the row's saved walk stood at `switched_off`.
- `R5d` ticked by hand and committed ends the phase, but for a walk saved at a node that sets that mark itself.
- `tests/test_docs_survey_agreement.py` is gone, and the modules own the rules it held.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A user-review round typed in a terminal.**: the opening, **The rows.**, **The start.** with its two bullets, **An input file that changed.** with its two, **The row's state between two calls.**, and a new bullet on the user's changes in the documentation phase, which points to the task run's rules and states only what differs.
- [ ] **A user-review round's docs phase.**: a bullet on what a typed round does otherwise, and what holds the graph to the instruction file now.
- [ ] `## What it is`, `## The executor`, `## The command line` and every other passage that says a typed round ends at its passed gates or hands over after `RG`.

**Verification:**

- `git grep -nE "passed gates|after .?RG|RG. once|docs_survey_agreement" -- devscene-flow-host/README.md`: each hit agrees with the facts above, or speaks of the gates themselves.
- Every module, function and heading the changed passages name exists.

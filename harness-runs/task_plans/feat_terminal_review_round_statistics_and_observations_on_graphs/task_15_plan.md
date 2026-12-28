### Task 15 — Document the two typed steps in the flow host's README

**Goal:** `devscene-flow-host/README.md` says how `run` and `returned` drive a user-review round's statistics and observations, and where the round is handed over.

**Depends on:** Tasks 1 to 5 and 9 for the behaviour, and Task 14 for the header of `flow-walker.sh`, which the README cites. The facts:

- The rows of a typed round run up to `REVIEW_OBSERVATIONS_PHASE`. The hand-overs are at an open `R4` and at the first open entry after `R5o`.
- Both rows are given the ledger's round. A fresh `run` goes by it while `R5s` or `R5o` is open in `HEAD` with every earlier entry resolved.
- `GuardedClosingFunctions` and `asked_before_agent` serve the round. An uncommitted block under the round's label is the run's when `round_closing_entries` derives the same entries.
- A walk saved at the observations' `commit` starts again at `write`; in a typed round an answered question there does too.
- The session's notes of a round are at `SESSION_ROUND_OBSERVATIONS`. `Observations.add_note` adds each, on both routes.
- `end_call` also commits what is left when the step landed in this very call, beside a newer review file.
- The verb `observations`, `Observations.hand_over` and the record's `handed_over` mark are gone.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A user-review round typed in a terminal.**: the opening, **The rows.**, **The start.** with its two bullets, **An input file that changed.** with its two, **The row's state between two calls.** and **Answers.** A new bullet on the user's changes in the two files points to **The user's changes and the closing files.** and states only what differs.
- [ ] The same part, **The observations**: when the file is written, what lands after the step, and the notes. Its two sub-bullets on the hand-over and its mark go.
- [ ] **A user-review round's branch statistics.** and **A user-review round's improvement observations.**: what a typed round does otherwise.
- [ ] `## The layers`, `## The command line` and its table of actions: the verb goes from the synopsis, the exit statuses, the prose and the hand-off line, and `next:` names the first open entry after `R5o`.
- [ ] Every other passage that says a typed round's flow host part ends with the documentation phase.

**Verification:**

- `git grep -nE "hand_over|handed_over|observations_call|after .?R5d|R5s" -- devscene-flow-host/README.md`: no hit names the removed code, and each other hit agrees with the facts above.
- Every module, function, test and heading the changed passages name exists.

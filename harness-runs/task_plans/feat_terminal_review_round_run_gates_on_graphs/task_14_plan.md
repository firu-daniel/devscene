### Task 14 — Document a round's typed gates in the flow host's README

**Goal:** The flow host's README says how `run` and `returned` drive a round's gates, where they hand over, and which module holds each rule.

**Depends on:** Tasks 1 to 6, whose names it uses, and Task 13, whose script header it cites. The behaviour to describe:

- The rows of a typed round run up to `REVIEW_RUN_GATES_PHASE`. The drive hands over at `R4` while it is open, and at the first open entry after `RG`. `end_drive` never follows.
- `run_review_gates_row` with a `terminal` works on the ledger's round. It starts each gate round without a launcher, and prints `wait` through `WaitNeeded` when the round outlasts the call.
- `GateScope` in `host/gate_units.py` says whose gates are meant, `TASK_GATES` or `round_gates(number)`. `host/terminal_gates.py` guards the user's files for both. A round's interrupted fix keeps its review files.
- A fresh typed `run` goes by the ledger's round while `HEAD` has `R3` and `RU` resolved and `RG` open.
- A typed start takes back uncommitted ticks in the round's test fix plans.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] `## What it is` and the lists of public names per module: the new names, and how far a typed round is driven.
- [ ] The passages that opens **A user-review round typed in a terminal.** and the bullet **The user's changes and the files of a gate round.**: the behaviour above. In the paragraph on a round's Run gates, say what differs on a typed route.
- [ ] `## The command line`: the verbs, the table of actions (`wait` for a round too, and what `next:` can name on `user_review`) and `observations`.
- [ ] `## Differences from flow-walker.sh`: the new suites in the list of which suite holds what.

**Verification:**

- `git grep -nE "after .?RU|updated UI-test plan|first open entry" -- devscene-flow-host/README.md`: every hit agrees with the behaviour above.
- Every module, function and suite the changed passages name exists.

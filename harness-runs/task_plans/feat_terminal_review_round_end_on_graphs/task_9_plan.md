### Task 9 — Prove that the last steps' observations land once

**Goal:** What goes wrong in a typed round's digest or completion is in that round's improvement observations as after a headless round, once, and in no other round's.

**Depends on:**

- Task 5: the end of each call commits what is left of the observations while the ledger's round is unfinished and `R5o` is resolved, also beside a newer review file.
- Task 6: `plant_observed`, a round with every entry up to `R5o` resolved; refusals and held pushes of the last two commits; `stops_after("R5o")`.

**What is there.** `test_terminal_round_observations.py` reads the whole observations file and fails on a line no expected entry explains. Its drives ended at `next: R5c`; now they go to the round's end.

### Targets

- `devscene-flow-host/tests/test_terminal_round_observations.py`

**Work:**

- [ ] The existing cases go to the round's end where that adds no entry, and otherwise end inside `stops_after("R5o")`. Their expected entries stay as they are.
- [ ] New cases, each against a headless round over the same failure: the digest not written, the digest not committed, the summary not written, the summary not committed, and a push of either commit that failed.
- [ ] A round cut after the observations, beside a newer review file, whose next call fails the digest: the entry is in the older round's commit, and the newer round, once started, does not hold it.
- [ ] A held push of the round's last commit, answered beside a newer review file: its entry is in the file once.
- [ ] Correct the module docstring's rule and its list of what is not covered.

**Verification:**

- Each new entry is a literal written from the step's own problem text.
- After every new case the file at `HEAD` holds each entry once, also when the command is typed once more.
- A park and a STOP in these steps add no entry kind the earlier parts do not have, so they get no case. The docstring says so.

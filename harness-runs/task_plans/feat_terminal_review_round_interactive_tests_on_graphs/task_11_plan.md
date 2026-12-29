### Task 11 — Derive three or more failed test rounds at the round's end

**Goal:** Three or more failed test rounds are in the round's committed observations once, with the final number, whoever resolved `R4`: the run, the user with a `[-]`, or a headless run that took over.

**Depends on:** Task 2: `failed_review_test_rounds(repo_root, state_dir, branch, review_round) -> int`, read from `HEAD` alone and `0` where `HEAD`'s ledger is not that round's.

**Why here.** The round's observations step already derives the counted conditions of the round from `HEAD` on every route. An entry made at the tick of `R4` would be missing when the run did not make that tick.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/round_closing_observations.py`
- `devscene-flow-host/src/devscene_flow_host/host/observations_step.py`
- `devscene-flow-host/tests/test_round_closing_observations.py`
- `devscene-flow-host/tests/test_observations_step.py`

**Work:**

- [ ] `_review_rounds` counts one more unit, `the round's interactive tests`, with the number of failed test rounds. It joins the `ROUNDS_PROBLEM` entry the same way the round's Run gates do, from `ROUNDS_THRESHOLD` on. It reads no notes file: `round_closing_block` derives the entry again after the notes are gone, to tell the run's text from the user's.
- [ ] `observations_step.py`: when the notes of a round are taken over, a note headed `The interactive tests needed three or more QA rounds` (`host/test_observations.py` → `ROUNDS_PROBLEM`) is left out while that number is at the threshold. Only a session that ran the tests from the older instructions writes it, and the same fact would be in the file twice. Every other note is taken over as today.
- [ ] The cases: three own failed rounds beside older ones of the task run, counted as three; two, which make no entry; the older session's note, left out at three and kept at two.

**Verification:**

- The existing cases of both suites pass unchanged, so a round that ran no interactive tests has the entries it had.
- Both docstrings state the new rule.

**Deviations from plan:**

- The older session's note is left out only when the number is at the threshold **and** the round's `ROUNDS_PROBLEM` entry was derived. When that entry could not be derived (an unreadable fix-plan index, for example), dropping the note would lose the fact instead of removing a duplicate, so the note is kept; a third case covers it.

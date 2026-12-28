### Task 8 — Prove that a round's observations land once

**Goal:** Prove that a typed round's observations file holds, after its own step, what a headless round would record of the same events, plus the session's notes, from every part the flow host drove, once each, and nothing of the task run or another round.

**Depends on:** Task 6: the planted round goes on through its observations on both routes, and `notes_tests` writes a note at `R4`. Tasks 1, 4 and 5 for the rules:

- Until the step, entries wait in a record outside the checkout. The step writes them in their drives' sections, then the notes, then the round's derived entries under `# User-review fix round <n>`, in one commit with `R5o`.
- An entry noticed after that commit lands in a second commit at the end of the same call.
- A commit that is refused ticks `R5o` alone. The end of the call commits the recorded entries and the notes again; the derived block is lost, as in a headless round.

### Targets

- `devscene-flow-host/tests/test_terminal_round_observations.py`
- `devscene-flow-host/tests/round_planning_run.py`
- `devscene-flow-host/tests/test_round_planning_run.py`, only for the two removed helpers

**Work:**

- [ ] Replace the session's played step in every case by the real one: the typed drive goes on to its hand-over after `R5o`. The cases per kind of entry stay, one each. The entry of the `STOP` file that ended the older drives goes where the round now ends by itself. Remove `take_over_observations` and `close_observations`.
- [ ] Replace the cases on one call handing over everything by one round with an entry from each part, a note, and derived entries, typed in one session and, once more, over several sessions. The file is read whole.
- [ ] New kinds: a writer that wrote no statistics, one that left the file unchanged, a refused statistics commit, and a push that failed at each of the two commits, the last landing in the second commit.
- [ ] Changes of route: a session that stopped before the step, finished headless with its notes taken over; and a headless round finished by a session. Keep the existing cases for takeovers in earlier parts.
- [ ] The next round: it gains nothing of a finished one, also when the older round's step landed beside the newer review file, when its commit was refused, and when a person took entries out of the file. Two rounds with one note heading each keep both notes.

**Verification:**

- Typed entries are literals, and a headless drive over the same answers leaves the same ones but for the differences the module docstring names: durations, costs, refused calls, session numbers, the second screen of a held push's answer, and the notes. Each is asserted.
- Any line of the file no expected entry explains fails the case.
- The file is in no commit before the step's.
- The module docstring no longer speaks of a call by the session.
- No kind of entry already proved in an earlier part, or in `test_terminal_observations_agreement.py` for a shared function, is run again for the two steps.

**Deviations from plan:**

- `test_round_planning_run.py` is unchanged: no case of it used `take_over_observations` or `close_observations`.
- The module docstring names two differences more than the plan lists, each asserted: a round handed over at `R4` has one section more, because the session types `run` again after the tests, and a headless drive that ends before the step commits what it has as it ends.
- `notes_tests` takes an `evidence`. Two notes equal in all four lines are kept once, so two rounds with one heading keep both notes only when the notes differ below it.
- Three cases are gone. A headless run that took over between the call and its commit has no call any more. A round interrupted and typed again twice is part of the round typed over five sessions. A fix that took three reviews leaves a derived entry only from three failed reviews on, which the review limit's case has.
- **Assumption:** the push that failed at each of the two commits is one case with both failures, since the first entry must be in the step's commit and the second in the one after it. Reversible: one row of `_CLOSING_KINDS`.

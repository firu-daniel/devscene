### Task 10 — Prove which round is at work and where it goes on

**Goal:** Prove that a typed round goes from its documents, or from its gates, to the step after its observations without the user typing anything, and that a newer review file mixes no two rounds and loses no older round's statistics or observations.

**Depends on:** Task 6: `plant_documented`, the statistics writer's answers, `notes_tests` and `stops_after`. Task 5's rules, restated:

- With `R3`, `RU`, `RG` and `R5d` resolved and `R5s` or `R5o` open in `HEAD`, a fresh typed `run` goes by the ledger's round, after an answered question too. Once `R5o` is resolved there, the next one starts a newer round.
- A headless run goes by the newest review file at once.
- A tick no commit holds is taken back.

### Targets

- `devscene-flow-host/tests/test_terminal_round_starts.py`

**Work:**

- [ ] The existing cases that end at `next: R5s` go on to `next: R5c`, or end inside `stops_after` where the case is about an earlier part. The cases that said a newer round starts once `R5d` is resolved now say so for `R5o`, or plant `R5s` and `R5o` resolved.
- [ ] One typed command from the review file to `next: R5c`, with the documentation phase on and with it off. The interactive tests are in between in one of the two, where the stand-in ticks `R4`.
- [ ] A newer review file dropped while the statistics writer is out, then the call that takes its return; and dropped beside an open question of each step, then the `run` after the answer. The statistics commit, the round label and the ledger stay the older round's up to `R5o`. Only the `run` after that starts the newer round, with its own ledger and no saved walk of the older one.
- [ ] A headless run that starts the newer round while the older one's statistics are open: the newer round has its own statistics and observations, and none of the older round's derived entries under its label.
- [ ] A round with `R5o` committed, typed again with a digest left uncommitted and with `R5c` ticked but not committed: it answers with the first open entry and leaves the files as they are, but for the tick.

**Verification:**

- Every case names the entry handed over and the ledger's first line as literals.
- What the session needs after the hand-over is asserted from disk once, on a fresh and on a resumed round: the round's number, its fix plan and findings folder, no uncommitted file of the run's, and no notes file left.
- The module docstring says that the ledger's round is at work until its observations are committed.
- No case repeats, for the two steps, what the same start rule already proves for an earlier entry.

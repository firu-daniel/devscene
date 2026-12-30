### Task 20 — Bring the shipped texts in line

**Goal:** What `init` writes into a repository says who runs the interactive tests of a user-review round typed in a terminal, and the two suites over the plugin's text, `untrusted-input-corpus.test.mjs` and `run-gates-park-answer.test.mjs`, allow the shortened fixes fork.

**Depends on:** Task 10, whose output the walker's header describes: `next: R4` with `findings: <path>` after a failed test round, the wait for a dev server on both engines, and a `run` that first stops a server an earlier session left.

**Where this task stops.** The copies under `scripts/` and `harness-runs/` are Task 25's.

### Targets

- `cli/templates/scripts/flow-walker.sh`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/improvement_observations/README.md`
- `cli/templates/state-dir/qa_reviews/README.md`
- `cli/templates/state-dir/scratch/README.md`
- `cli/test/untrusted-input-corpus.test.mjs`
- `cli/test/run-gates-park-answer.test.mjs`

**Work:**

- [ ] `flow-walker.sh`, comments only: a round is handed to the session at `R4` after each failed test round, for the fixes of the list `findings:` names, after which the session issues `run` again; the flow host ticks `R4`; `wait` for a starting dev server is on `task` and `user_review`; `done` has the `findings:` line.
- [ ] `flow_progress/README.md`: in a round typed in a terminal the flow host flips `R4` too, and the session flips none.
- [ ] `improvement_observations/README.md`, `qa_reviews/README.md`: the flow host writes and commits the merged list and notes the blocked tests in a round typed in a terminal as in a delivery run. There it numbers the test rounds after the ones the branch already holds. The session has the list fixed. The hand-started flows keep their text.
- [ ] `scratch/README.md`: a round's notes file is about the fixes; the report file holds only assumptions the session made in them; the dev server's log and the set-aside folders are a round's too.
- [ ] The two suites, for `plugin/instructions/user_review_fixes_instructions_autonomous.md`, whose **On resume** paragraph Task 22 removes.
  - `untrusted-input-corpus.test.mjs`: the file moves from the `expected` map of the case `markers-citation` to files that may carry the citation once or not at all, for that case alone.
  - `run-gates-park-answer.test.mjs`: remove the check that the fork forbids opening a Phase G answer: case `(g)`, `PHASE_G_NO_READ`, `FIXES_CARRIER`, `assertReviewForkForbidsReading`, `fixesSample` with the three sample cases built on it, and any header words that claim this check. Remove the closing case on a fork that binds `none` too, since the `none` sample of `assertBindsLookup` already proves what is left of it. Case `(d)`, the lookup samples and every check on the core and the agents stay as they are.

**Verification:**

- `git diff` of `flow-walker.sh` touches comment lines only.
- Both suites pass on the fork as it stands before Task 22, and neither requires the citation or the Phase G sentence of it: `grep -nE "PHASE_G_NO_READ|FIXES_CARRIER|fixesSample|assertReviewForkForbidsReading" cli/test/run-gates-park-answer.test.mjs` finds nothing.
- No changed text calls a round's testers, server or tick of `R4` the session's.

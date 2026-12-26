### Task 15 — Document the typed fixes in the flow host's README

**Goal:** `devscene-flow-host/README.md` describes how the package drives a typed round's fixes and what differs from a headless drive.

**Depends on:** Tasks 1 to 6 for the behaviour, and Task 14 for the header of `cli/templates/scripts/flow-walker.sh`, which this README cites.

**What to describe.**

- `run --engine user_review` and `returned` go from the committed fix plan straight into the fixes, over `user_review_fixes`, and hand off at the first open entry after `R3`.
- Whose a file is: `host/task_files.py` with `fix_round`. The user's files are left out of a fix's commit, and an interrupted fix is put back with a copy, except its review files.
- The fix row is bound to the ledger's round, so a newer review file waits until the next `run`.
- Once `R3` is resolved, a typed run asks about nothing a later step left uncommitted.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] `## The command line`: how far `run` and `returned` go on `user_review`, the entries `next:` can name, and what `observations` hands over.
- [ ] The passages that say the fix row runs headless only, that a typed round stops after fix planning, or that a headless run's started fix is asked about.
- [ ] The parts of the package a typed run uses: `TerminalLoop` and `TaskFiles` serve a round's fixes too, and the Run gates row of a round still does not.
- [ ] `## Differences from flow-walker.sh`, if an entry there names a typed round's extent.

**Verification:**

- `git grep -nE "committed fix plan|R3" -- devscene-flow-host/README.md`: every hit agrees with the four facts above.
- Every module, symbol and heading the new text names exists.

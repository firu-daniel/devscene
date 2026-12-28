### Task 16 — Document the round's end in the flow host's README

**Goal:** `devscene-flow-host/README.md` says how a user-review round typed in a terminal ends, and names the module that owns each rule.

**Depends on:**

- Tasks 1 to 5: the two rows with the guard, `host/round_at_work.py` with `round_under_way` and `round_is_finishing`, the command's `done` action and its note on a waiting review file.
- Task 15: the headers of `flow-walker.sh` and `run-summary.sh`, which this README cites.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] The part on a user-review round typed in a terminal: the last two rows run in the call that ends the observations, with no agent; the interactive tests are the session's only part, handed over at `R4`; no end-of-run check follows; what a failed digest or summary leaves and where it is told.
- [ ] In the same part, which round is at work and until when: any entry up to `R5` open in `HEAD`, or the last commit's push or walk still outstanding. A headless drive goes by the newest review file.
- [ ] The user's changes in the digest and the summary: asked about before the write and before the commit, how the run's own section is recognised, and what cannot be told apart. Correct the sentences that call these two files the session's.
- [ ] The descriptions of the round's digest and completion rows: both routes walk them, and what differs with a `terminal`. The `done` row of the command line's table: `next:` is `R4` alone on `user_review`.
- [ ] Drop `put-back` and the digest's instruction file wherever named, and name the new test suites where the README lists what holds these rules.

**Verification:**

- `git grep -nE "after \`R5o\`|session has ticked that|the session's to write|clarification_digest_instructions" -- devscene-flow-host/README.md`: each hit left is true of the code.
- Each module, function and suite the new text names exists.
- A rule a module's docstring owns is named with that module and not restated in full.

### Task 18 — Free the corpus suites from the fixes fork

**Goal:** Take `plugin/instructions/user_review_fixes_instructions_autonomous.md` out of the four suites that read it, so that Task 22 can delete it, and keep every check they make of the other files.

**Depends on:** nothing under `cli/`. The suites have to pass while the file still exists and after it is gone.

### Targets

- `cli/test/commit-step-calls.test.mjs`
- `cli/test/gate-launcher-entry-points.test.mjs`
- `cli/test/run-gates-park-answer.test.mjs`
- `cli/test/untrusted-input-corpus.test.mjs`

**Work:**

- [ ] `commit-step-calls.test.mjs`: remove `AUTONOMOUS_FORK` and case (c). Keep `UNPUSHED` and `PUSHED`, which case (d) uses. Move case (d)'s two assertions on a `<commit_call>` row into one function over the row's text, which case (d) calls for each semi-autonomous fork. In place of case (c), add a case that gives that function three rows written in the suite: one with the `UNPUSHED` value, which it accepts, and one with the `PUSHED` value and one with neither, each of which it must reject. The header's rule now names the two semi-autonomous forks and that neither carries `--push`. Remove its "Red once" note: the new case proves that the check can fail. Edit no file under `plugin/`, not even for a moment.
- [ ] `gate-launcher-entry-points.test.mjs`: drop the file from `FILES`, and correct the count of forks in the header.
- [ ] `run-gates-park-answer.test.mjs`: drop `REVIEW_FORK`, `assertBindsLookup`, `LOOKUP` and `LOOKUP_ROW` and their sample cases, unless a check of another file uses them. Case (d) keeps its half on the core, which names no clarification path, under a title that says that. In the header, no session of an autonomous flow reads a fork.
- [ ] `untrusted-input-corpus.test.mjs`: drop the file from `OPTIONAL_CITERS`.

**Verification:**

- The four suites pass with the file in place.
- `git grep -n "user_review_fixes_instructions_autonomous" -- cli/test` prints nothing.

### Task 13 — Drive the digest end to end, with stubbed agents

**Goal:** Prove the branch's behaviour through the real command and the real engine loop, with agents, the commit wrapper, the push script and the restore script stubbed.

**Depends on:**

- Task 9, the block: `## question_<n>`, then the question file and the answer file whole, each between marker lines inside a fence; and the literal `no answer file on disk — resolved out of band` for a question with no answer.
- Task 10, the log lines `D: the clarification digest was not written: <cause>` and `D: the clarification digest was not committed: <cause>`, each with one `silent-failure` observation.
- Task 12, the row after the observations, owning `Dc`, handing off at `D`, narrated `[digest-drive] `. It also left `tests/observed_run.py` planting `Dc` `[x]`.

**The existing pieces.** `tests/observed_run.py` → `ObservedRun` plants a run whose wrapper makes real commits, and `drive()` runs the command and checks every committed observations file for machine paths. With `planned=True` only the closing steps are left to drive. Extend it, and leave the meaning of its present arguments alone.

### Targets

- `devscene-flow-host/tests/observed_run.py`
- `devscene-flow-host/tests/test_clarification_digest_drive.py` (new)

**Work:**

- [ ] **The planted run.** `ObservedRun` takes `digest_open`, default `False`, which plants `Dc` open. The wrapper gains the kind `clarification-digest`, with the path `harness-runs/clarification_digests/feat_x.md` and the subject `chore: Record clarification digest for feat_x`; its `refuse-<kind>` marker works for it unchanged, and one marker kills the driver at this commit, once, as `kill-driver` does at the observations commit. The machine-path check also covers every committed digest.
- [ ] **The ordinary run.** With `question_10` at the top level, `question_2` archived with its answer, and a question with no answer, one drive commits the observations, then the digest with `Dc` ticked in the same commit, and hands off at `D`. The blocks are in index order, each file's text is in the digest whole, and no agent beyond the statistics writer ran.
- [ ] **No park, and a second run.** With no question file there is no digest file and no commit with its subject, and `Dc` is ticked by its own commit. A drive killed at the digest commit, then resumed, has each block once. A digest already committed with an engine-format block for `question_1` keeps those bytes, and gains only `question_2`.
- [ ] **Hostile text and paths.** A question holding an unclosed fence, the line `## question_3 — x` and its own END marker, followed by a real `question_3`: both blocks are there, and everything the question file holds sits between its block's marker lines. Question and answer text naming the worktree, the main checkout, the home directory and the temporary root leaves none of them in any commit.
- [ ] **Failure.** With the wrapper refusing the digest commit, and with the digest directory not writable, skipped for root: the cause is logged, `Dc` is ticked by its own commit, the observation is in the committed observations file, no question is written, and the drive hands off at `D`.

**Verification:**

- `tests/test_clarification_digest_drive.py` passes.
- No case sleeps for a fixed time or asserts a duration.
- Every expected value in the suite is a literal written from this file, never read from the code under test.

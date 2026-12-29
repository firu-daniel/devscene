### Task 26 — Update the maintainer notes on the instruction files

**Goal:** `docs/instruction-files.md` tells a maintainer which text the flow host reads or replaces for a user-review round's interactive tests, and what is left to the session.

**Depends on:** Tasks 21 to 23: the fixes fork covers `### E.3 Fix loop` alone, the flow host flips every ledger entry of a round, and `next: R4` comes with a `findings:` line after each failed test round.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] The passage on the one autonomous fork and what it covers: the fixes of a failed test round. The user-review core's QA.1+ now serves the semi-autonomous fork as steps, and the flow host by what it duplicates.
- [ ] A change to the orchestration core's `## Phase E — QA testing` is an edit to the flow host for both typed flows. In a round typed in a terminal the session runs `### E.3 Fix loop` from it, and the semi-autonomous flows run the whole phase. A change to `MAX_QA_ROUNDS` in either core is held by check `tests-round-cap`.
- [ ] The ledger and pause passages: the flow host flips every entry of a round and honours a pause, except during the session's fixes. The passages on a session's flip and on the flip of `R4` as a commit point go. The session's commits are each fix and the dispatch-additions record.
- [ ] The notes and the report: which entries the fork still derives, which the flow host makes, and that the report file holds assumptions made in the fixes. The actions: `wait` for a server on both engines, and `next:` with `findings:`, once per failed test round.
- [ ] The lists under `## 1. Who cites each shared module`, `### Files that declare bindings` and `### Sanctioned cross-fork anchors`, wherever Tasks 21 to 23 added or removed a citation. Re-derive them by the greps the file gives.

**Verification:**

- `grep -nE "R4|interactive tests" docs/instruction-files.md` shows no sentence that has a round's session run a test or flip an entry.
- Every heading the file cites in a plugin file exists.

**Deviations from plan:**

- Beyond the listed passages, two more changed in `docs/instruction-files.md`: the note on when the dispatch-additions record is written, since Task 23 gave a round's fixes their own write point, and a missing line break before the bullet on Phase G.

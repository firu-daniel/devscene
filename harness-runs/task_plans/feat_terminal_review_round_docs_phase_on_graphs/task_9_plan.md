### Task 9 — Prove interruptions, stops and changes of route in a round's docs phase

**Goal:** Prove that a round's documentation phase cut at any step goes on from there, on the same route or the other. It makes no committed survey and no committed document again, asks about none of the run's own leftovers, and commits nothing an interrupted agent left as another step's work.

**Depends on:** Task 6's planted round: `plant_gated`, the kills at a commit, the refused commits, the cut of a session at an agent, `drive_headless(until="R5d")`. What an interrupted step left counts as the run's when the docs progress record and `HEAD` show it. A stop inside the phase makes the next start check the target list again and go on from the progress record.

**The model to follow** is `test_terminal_docs_phase_interruptions.py`, the same suite for a task run.

### Targets

- `devscene-flow-host/tests/test_terminal_review_docs_interruptions.py` (new)

**Work:**

- [ ] The session cut at the survey, the writer, the reviewer, the reviser and the `INDEX`'s writer, before each wrote and after, then the command typed again, and the same with a headless run going on. A headless drive cut at each of these, with a session going on. An interrupted writer also leaves a file no target names: it is in no commit.
- [ ] A kill at the list's first commit, at a document's, at a skipped target's and at the tick of `R5d`, before the commit and right after it landed, each in three orders: session then session, session then headless, headless then session.
- [ ] STOP, the kill switch and PAUSE while an agent is out and between two calls, and three overloaded returns. `action: stopped` names the file and the command. Each is then continued both ways.
- [ ] Each question of the phase left open at the session's end, then asked again by the next `run` with nothing driven, answered and gone on from, on both routes; and an answer already written when the session ended. A kill after the answer about the switched-off phase was read and before the entry was committed does not ask again when the walk still stands there.
- [ ] A `returned` typed after the other route went on exits `1` with nothing changed.

**Verification:**

- Every case ends with the list, documents, ticks, ledger marks and commit subjects of the uninterrupted round. An added commit or review file is a literal where it occurs.
- No `chore: Record docs targets for feat_x` carries a second survey of the round, and no document is written again once its commit landed: the prompts of the whole case show it.
- After STOP or the kill switch a survey's list may still be uncommitted. The next start commits it with no second survey.
- A round whose documentation phase is over, started again with an uncommitted statistics file, document and source file, answers `next: R5s` and leaves them as they are.

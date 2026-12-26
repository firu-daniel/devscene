### Task 9 — Prove interruptions, stops and changes of route in the docs phase

**Goal:** Prove that a documentation phase cut at any step goes on from there, on the same route or the other, makes no committed survey and no committed document again, asks about none of the run's own leftovers, and commits nothing an interrupted agent left as another step's work.

**Depends on:** Task 7's planted run: `commit_gates`, the kills at a commit, the refused commits, the cut of a session at an agent, `drive(until="Dd")`. Task 3's rule, by which what an interrupted step of the run left counts as the run's when the docs progress record and `HEAD` show it.

### Targets

- `devscene-flow-host/tests/test_terminal_docs_phase_interruptions.py` (new)

**Work:**

- [ ] The session cut at the survey, the writer, the reviewer, the reviser and the `INDEX`'s writer, before each wrote and after, then the command typed again, and the same with a headless run going on. A headless drive cut at each of these, with a session going on. An interrupted writer also leaves a file no target names: it is in no commit.
- [ ] A kill at the list's first commit, at a document's, at a skipped target's and at the tick of `Dd`, before the commit and right after it landed, each in three orders: session then session, session then headless, headless then session. The next run asks nothing about the files the kill left.
- [ ] A commit refused twice for a skipped target, with the run then cut: the next run goes on, asks nothing about the lines and review files left behind, and commits them with the list.
- [ ] STOP, the kill switch and PAUSE while an agent is out and between two calls: its answer is kept before the run stops, a survey's list is committed first, and `action: stopped` names the file and the command. Three overloaded returns stop the run as `undelivered`. Each is then continued both ways.
- [ ] Each question of the phase left open at the session's end, then asked again by the next `run` with nothing driven, answered and gone on from, on both routes; and an answer already written when the session ended. A `returned` typed after the other route went on exits `1` with nothing changed.

**Verification:**

- Every case ends with the list, documents, ticks, ledger marks and commit subjects of the uninterrupted run. An added commit or review file is a literal where it occurs.
- No `chore: Record docs targets for feat_x` carries a second survey of the run, and no document is written again once its commit landed: the prompts of the whole case show it.
- A run whose documentation phase is over, started again with an uncommitted statistics file, document and source file, answers `next: Ds` and leaves them as they are.

**Deviations from plan:**

- The plan says a survey's list is committed before STOP, the kill switch and PAUSE stop the run. That holds for PAUSE alone: `graphscene/README.md` → **STOP and PAUSE.** asks STOP before every call and exempts a node flagged `atomicWithPredecessor` from PAUSE only. After STOP or the kill switch the list stays on disk uncommitted, and the next start commits it with no second survey. The suite asserts both.
- **Assumption:** the question about the user's own changes is not among "each question of the phase" here, since Task 10 proves it on its own; the module docstring lists it as not covered. Reversible: it is one more `_Question`.

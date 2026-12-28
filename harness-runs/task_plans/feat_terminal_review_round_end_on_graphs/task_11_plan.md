### Task 11 — Prove interruptions, stops and changes of route at the round's end

**Goal:** Prove that a round cut in its digest or its completion goes on from there, on the same route or the other. It repeats no committed step, passes over none whose work was not committed, and commits nothing an interrupted step left behind as another step's work.

**Depends on:** Task 6: `plant_observed`, a round with every entry up to `R5o` resolved and question files; the kills at `clarification-digest-R5c`, `run-summary-R5`, `ledger-flip-R5c` and `ledger-flip-R5`; the refused commits; the headless drive to the round's end. The rules, restated:

- A digest or a section written and not committed is written again. The digest then holds each block once and the summary the section once.
- An uncommitted tick is taken back before anything else commits the ledger.
- A question at a step's commit, once answered, starts that step again.
- None of the run's own leftovers is asked about.

**The model to follow** is `test_terminal_review_closing_interruptions.py`, the same suite for the two steps before.

### Targets

- `devscene-flow-host/tests/test_terminal_review_end_interruptions.py` (new)

**Work:**

- [ ] A kill at each of the two commits, before it, with the tick made and nothing committed, and right after it landed, and at the lone tick of each entry: session then session, session then headless, headless then session. Leave out an order that meets the same saved walk and the same files as another one.
- [ ] A kill between the summary's write and the note of its digest, by a fault raised there: nothing is asked, and one section is committed.
- [ ] STOP, the kill switch and PAUSE, each present before one of the two steps: `action: stopped` names the file and the command, no later step has run, and the round goes on once the file is gone.
- [ ] A question of each step left open at the session's end: asked again by the next `run` with nothing driven, then answered and gone on from, on both routes. An answer already written when the session ended. The user's change asked about at each commit by a session and put back, with a headless run going on: the digest and the section are not lost.
- [ ] A refused commit in a round whose branch has no summary at `HEAD`, and then the next round: the next round's commit holds both sections, and nothing is asked.

**Verification:**

- Every case ends with the digest, section, ledger marks and commit subjects of the uninterrupted round. An added commit is a literal where it occurs.
- The commit of one step holds no file of the other.
- The module docstring names the combinations left out and the case that already proves each, those of `test_user_review_digest_interruptions.py` and `test_user_review_complete_interruptions.py` included.

**Deviations from plan:**

- "Headless then session" is there only for the digest and the section written and not committed. At a lone tick and right after a landed commit, a headless drive leaves the walk and the files a killed session leaves, so that order is left out, as the first Work bullet asks.
- The refused tick of `R5` is not among the questions left open: the one of `R5c` stands for both. A held push of the last commit was added, because every entry is resolved by then and the open question alone keeps the round at work.
- **Assumption:** each stop is one case, STOP before the digest and the other two before the completion, continued on one route. Both rows take the same signals. Reversible: more parameters of one test.
- **Assumption:** a stop is placed as the engine enters the step's row, by a wrapper around the row's runner, since a file placed any earlier stops the drive before that row. Reversible: one helper inside the test.

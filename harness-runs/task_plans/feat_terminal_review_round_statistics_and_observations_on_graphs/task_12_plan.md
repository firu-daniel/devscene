### Task 12 — Prove interruptions, stops and changes of route in the two steps

**Goal:** Prove that a round cut in its statistics or its observations goes on from there, on the same route or the other. It repeats no committed step, passes over none whose work was not committed, and commits nothing an interrupted step left behind as another step's work.

**Depends on:** Task 6's planted round: `plant_documented`, the kills at a commit, the cut of a session at an agent, the refused commits, `drive_headless(until="R5o")`. The rules, restated:

- A round whose statistics were written and not committed has the writer sent out again, on either route.
- A round whose observations were written and not committed writes them again; the block is then in the commit once.
- None of the run's own leftovers is asked about, a headless drive's included.

**The model to follow** is `test_terminal_closing_interruptions.py`, the same suite for a task run.

### Targets

- `devscene-flow-host/tests/test_terminal_review_closing_interruptions.py` (new)

**Work:**

- [ ] The session cut at the statistics writer, before it wrote and after, then the command typed again, and the same with a headless run going on. A headless drive cut there, with a session going on.
- [ ] A kill at the statistics' commit and at the observations' commit, before it and right after it landed, and at the lone tick of each entry, in the orders session then session, session then headless, and headless then session. Leave out an order that meets the same saved walk and the same files as another one.
- [ ] A kill between the observations' write and the note of its digest, by a fault raised there: nothing is asked, and the block is committed once.
- [ ] STOP while the writer is out and, after its return, before the commit; the kill switch and PAUSE at one of these points each; and three overloaded returns. `action: stopped` names the file and the command. Each is then continued on one route.
- [ ] A question of each step left open at the session's end, asked again by the next `run` with nothing driven, then answered and gone on from, on both routes; and an answer already written when the session ended. A `returned` typed after the other route went on exits `1` with nothing changed.

**Verification:**

- Every case ends with the statistics, observations, ledger marks and commit subjects of the uninterrupted round. An added commit is a literal where it occurs.
- After every case `HEAD` holds one `chore: Update branch statistics for feat_x` of this round and the round's label once.
- The commit of one step holds no file of the other.
- The module docstring names the combinations left out and the case that already proves each.

**Deviations from plan:**

- **A defect found and not fixed.** A session is killed with the tick of `R5o` made on disk and the observations' commit not landed, and a headless run goes on. `reopen_uncommitted_tick` of a headless round leaves `R5s` and `R5o` out, so the start commits the ledger as it is on disk. `Observations.start` has dropped the uncommitted block by then, and the walk goes on at `commit`: the round's block is lost. The same kill at `R5s` loses nothing, but the statistics follow without their tick and the writer does not go out again, against the first rule under `**Depends on:**`. The story keeps headless runs as before and this task's targets hold no source file, so the suite asserts both as they are today and its docstring names them. The fix would be to add `R5s` and `R5o` to `_ROUND_ENTRIES` in `devscene-flow-host/src/devscene_flow_host/host/fix_item_entry.py`; it was not tried.
- Not every case ends with one statistics commit and the round's label once. A lone tick of `R5s` needs a writer that wrote nothing, and one of `R5o` a refused commit of the observations, whose block is lost on either route. Those cases end as the same round does uninterrupted.
- No order of the kills is left out: a session and a headless drive leave different records of their observations, so no two orders meet the same files.
- The question of the observations' step is a held push of its commit. A refused tick of `R5o` would cost the round its label; `test_terminal_review_closing_agreement.py` has it.
- **Assumption:** the kills also have the point where the tick is made and nothing is committed, which the plan does not list and the model suite has. Reversible: one word in each of two rows of `_KILLS`.

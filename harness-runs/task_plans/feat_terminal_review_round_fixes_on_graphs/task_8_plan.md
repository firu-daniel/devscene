### Task 8 — Prove that a round starts its fixes, and a fixed one goes straight on

**Goal:** `test_terminal_round_starts.py` holds that a planned round goes to its first open fix, that a round whose fixes are all committed goes to its first open step and touches nothing, and that the session finds what it needs from there.

**Depends on:** Task 7: `round_planning_run.py` with ticked plans by default, open findings on request, a round planted at `R3`, and drives that end after `R3`.

### Targets

- `devscene-flow-host/tests/test_terminal_round_starts.py`

**Work:**

- [ ] The cases on a new round over a finished task run and over a finished round end after `R3`. A saved walk and an uncommitted fix that an older round left are neither gone on with nor committed by the new one.
- [ ] A planned round typed again: with no fix made, with the first one committed, and with nothing to fix. The first agent out is the first open finding's implementer, or none.
- [ ] A round with `R3` resolved, typed again with leftovers of an interrupted later step: a changed source file, a new file, a half-written test fix plan and an edited UI-test plan. It ends in the first open entry with no question, no agent and no commit, and every file keeps its bytes. The case that asks first about a source file is replaced.
- [ ] A tick of `RU`, `R4`, `R5s` or `R5o` that no commit holds, one case each, with every entry before it resolved in `HEAD` and its step's artifact uncommitted: the ledger has the entry open again, `next:` names it, no commit holds the tick, and the artifact keeps its bytes.
- [ ] At the hand-off, on a fresh and on a resumed round, with findings and with none: the round's number is in the ledger's first line, its index and folder are at `HEAD` with every entry `[x]`, no file of the run's is uncommitted, and an answered pair of a later phase is where it was.

**Verification:**

- Commits, ledger marks, prompts and files are compared with literals.
- An agent CLI first on `PATH` fails a case when the typed route calls it.

**Deviations from plan:**

- `devscene-flow-host/tests/round_planning_run.py` is edited too: `plant_finished_round(typed=True)` now leaves the saved walk of the fixes as well, since a typed round runs them. Only this suite calls it.
- The case in which a headless run takes the new round over is kept, though the plan does not list it. Its plan now has an open fix, and the session ends where the implementer is handed out.
- The uncommitted fix of an older round holds a changed tracked file and a new one. The new round asks about the tracked file before it plans, and the case puts it back. The new file stays uncommitted without a question.

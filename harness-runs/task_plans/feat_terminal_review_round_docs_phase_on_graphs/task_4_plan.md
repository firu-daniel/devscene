### Task 4 — Drive a round's docs phase after its gates

**Goal:** `run_engine` with a terminal on the `user_review` engine goes from the passed gates straight on to the documentation phase, and hands over at the first open entry after `R5d`. The ledger's round stays at work until `R5d` is committed.

**Depends on:** Task 3: `run_review_docs_row(request, worked_in_this_drive=…, round_number=<n>)`. Its `AgentsNeeded` and `PromptEdited` pass through this engine.

**What is there**, all in `host/engine_run.py`:

- `_rows_to_run` ends a typed round's table at `REVIEW_RUN_GATES_PHASE`. The ledger's order after it is `R5d`, `R5s`, `R5o`, `R5c`, `R5`.
- `_round_under_way` makes a fresh `run` go by the ledger's round while `RG` is open in `HEAD`, with `R3` and `RU` resolved.
- `_LEDGER_ROUND_FLOWS` names the rows after which `require_screened_fixes` is the check before a hand-over.
- `reopen_uncommitted_tick` is already given `R5d` and takes back a tick of it that no commit holds.
- `_docs_marked_by_hand` ends a typed task run's docs row when `Dd` holds a mark that the saved node cannot have set. It reads the task run's entry and section.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `_rows_to_run` goes up to `REVIEW_DOCS_PHASE`. `_run_review_docs_row` passes the ledger's round, `_fix_round(…, typed=True)`, with a `terminal`, and none in a headless drive. The docs row joins `_LEDGER_ROUND_FLOWS`.
- [ ] `_round_under_way` also holds while `HEAD`'s ledger has `R3`, `RU` and `RG` resolved and `R5d` open. With `R5d` `[-]` or `[x]` there, the next fresh `run` starts a newer round, as it does today after `RG`.
- [ ] `_docs_marked_by_hand` serves both docs rows, given the entry and the run whose section is meant. In a round it matters for a mark that `HEAD` holds, since a typed start takes back any other.
- [ ] Update the module docstring and `EngineRequest`'s: which rows run, where the drive hands over, when the start goes by the ledger's round, whose the docs row's round is, which check comes before a hand-over, and that what a later step left is the session's from `R5d` on.

**Verification:**

- `test_engine_run.py`, headless cases unchanged:
  - From the gates' pass to the docs row in one drive, and a hand-over at `R5s`. With `R5d` `[-]`, from the gates to `R5s` with the docs row's runner not called. With `R5d` ticked and `R5s` ticked by the session, a hand-over at `R5o`.
  - A `returned` call goes straight to the docs row, with no gate, setup or held-push step recorded.
- A newer review file dropped while the docs row's agent is out, beside its open question and between two calls, then a fresh `run`: the ledger stays the older round's and its docs row goes on. After `R5d` is committed the next `run` starts the newer round. A headless drive starts the newer round at once, as before.
- `R5d` resolved, with a statistics file, a document and a source file left uncommitted: no question, no row run, every byte kept, a hand-over at the first open entry.
- An uncommitted tick of `R5d` is taken back and the row runs. A committed one with a walk saved at `next` resolves the row. One with a walk saved at `tick` runs it.
- An edited review file met by the docs row takes the start again in the same call, for the same round, and the row then runs.
- The cases that ended in `next_entry="R5d"` now run the docs row. Each keeps its other expectations.

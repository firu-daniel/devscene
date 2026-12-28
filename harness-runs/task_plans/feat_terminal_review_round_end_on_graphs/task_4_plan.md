### Task 4 — Keep the ledger's round at work until it is finished

**Goal:** `run_engine` with a terminal on the `user_review` engine goes from the observations straight on to the digest and the completion, and hands off with no entry open. The ledger's round stays at work until `R5` is committed and nothing of its last step is outstanding, also beside a newer review file.

**Depends on:** Task 2: `run_review_digest_row(request, worked_in_this_drive=…, round_number=<n>)`. Task 3: `run_review_complete_row` with the same arguments.

**What is there**, in `host/engine_run.py`:

- `_rows_to_run` ends a typed round's table at `REVIEW_OBSERVATIONS_PHASE`.
- `_round_under_way` makes a fresh `run` go by the ledger's round while a step up to `R5o` is open in `HEAD`. It is asked before the start.
- `_LEDGER_ROUND_FLOWS` names the rows after which `require_screened_fixes` is the check before a hand-off.
- `_FIXES_AND_LATER_ENTRIES` already takes back uncommitted ticks of `R5c` and `R5` in a typed start. A headless start takes them back too (`host/fix_item_entry.py` → `_ROUND_ENTRIES`), and lets the digest and the summary of an interrupted step stand. So no headless code changes here.
- `_drive` reads `answered_held_push` before the rows. After the commit that ticks `R5`, a held push asks its question with every entry resolved and the row's walk at its end. So the ledger alone does not tell that the round is still waiting.

**Where this task stops.** The suites that drive a planted round to `next: R5c` fail from this commit on. Tasks 6, 7, 9 and 10 bring them in line; edit none of them here.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/round_at_work.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_round_at_work.py` (new)
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `round_at_work.py` takes `_round_under_way` over as `round_under_way(repo_root, state_dir, branch) -> bool`. It now also holds while `HEAD`'s ledger has `R3`, `RU`, `RG` and `R5d` resolved and any of `R5s`, `R5o`, `R5c` and `R5` open.
- [ ] Add there `round_is_finishing(repo_root, state_dir, branch, graph, *, push_answered: bool) -> bool`, `graph` being the completion row's. It holds when `HEAD`'s ledger is a round's with `R5` resolved and either `push_answered` is true or the row's walk is saved as a `Call`, or as an `Interrupt` at a function node resuming at itself. Task 5 uses both functions.
- [ ] A typed start that resumes no row goes by the ledger's round when either function holds. `push_answered` is whether this drive used the answer to a held push. A headless start asks neither.
- [ ] `_rows_to_run` goes away: a typed round runs the whole table. The two runners pass the ledger's round with a `terminal` and none without. Both flows join `_LEDGER_ROUND_FLOWS`.
- [ ] Update the docstrings of the module, `EngineRequest` and `EngineOutcome`: which rows run, the one hand-off left at `R4`, whose round the last two rows are, when a start goes by the ledger's round, and that a mark of `R5c` or `R5` the user committed counts as that step being done unless the row's walk is saved at a function node.

**Verification:**

- `test_round_at_work.py`, both functions over planted ledgers and walks: each of the four closing entries open; all resolved; all resolved with the walk at a `Call`, at a park and at its end; the same with `push_answered`; a task run's ledger; no ledger.
- `test_engine_run.py`, headless cases unchanged:
  - from the observations row to the digest and the completion, then a hand-off with `next_entry` `None` and `already_finished` false;
  - a fresh `run` beside a newer review file goes on with the ledger's round while `R5c` or `R5` is open and after an answered held push of the last commit, and starts the newer round once the round is finished; a headless drive starts the newer one at once, as before;
  - a finished round typed again: no row run, `already_finished` true;
  - a review file edited during the last two rows: they finish, then the start is taken again for the same round, and `already_finished` is false.
- The cases that ended in `next_entry="R5c"` or `"R5"` now go on. Each keeps its other expectations. A case that only showed the old hand-off is removed.

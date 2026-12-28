### Task 5 — Drive a typed round through its observations

**Goal:** `run_engine` with a terminal on the `user_review` engine goes from the documentation phase straight on to the statistics and the observations, and hands over at the first open entry after `R5o`. The ledger's round stays at work until `R5o` is committed, and no entry of it reaches another round.

**Depends on:** Task 3: `run_review_statistics_row(request, worked_in_this_drive=…, round_number=<n>)`, whose `AgentsNeeded` and `PromptEdited` pass through this engine. Task 4: `run_review_observations_row` with the same arguments.

**What is there.**

- `host/engine_run.py`: `_rows_to_run` ends a typed round's table at `REVIEW_DOCS_PHASE`. `_round_under_way` makes a fresh `run` go by the ledger's round while `RG` or `R5d` is open in `HEAD`. `_LEDGER_ROUND_FLOWS` names the rows after which `require_screened_fixes` is the check before a hand-over. `reopen_uncommitted_tick` already takes back an uncommitted tick of `R5s` and `R5o`.
- `host/terminal_observations.py` → `end_call` ends each call's observations. It commits what is left only when `HEAD`'s ledger has `R5o` resolved and is the active round's. Beside a newer review file the ledger's round is not the active one, so what was noticed after the step's commit, a push that failed for example, would stay in the record and go into the newer round.
- `commands/terminal_run.py` → `_observed` awaits `end_call` once per call.

**Where this task stops.** The suites that drive a planted round to `next: R5s` fail from this commit on. Tasks 6 to 8 and 10 bring them in line; edit none of them here.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_observations.py`
- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/tests/test_engine_run.py`, `devscene-flow-host/tests/test_terminal_observations.py`

**Work:**

- [ ] `_rows_to_run` goes up to `REVIEW_OBSERVATIONS_PHASE`. The two runners pass the ledger's round, `_fix_round(…, typed=True)`, with a `terminal`, and none in a headless drive. Both flows join `_LEDGER_ROUND_FLOWS`.
- [ ] `_round_under_way` also holds while `HEAD`'s ledger has `R3`, `RU`, `RG` and `R5d` resolved and `R5s` or `R5o` open. With `R5o` resolved there, the next fresh `run` starts a newer round.
- [ ] `end_call` also commits what is left when the step landed in this very call. The caller reads, before the drive, the header of `HEAD`'s ledger while its step is open; the step landed in this call when it is resolved at the end in a ledger with the same header. A call that starts a newer round while `HEAD` still holds the finished older ledger keeps suspending.
- [ ] Update the docstrings of the three modules and `EngineRequest`'s: which rows run, where the drive hands over, whose round the two rows are, when the start goes by the ledger's round, and that a mark of `R5s` or `R5o` the user committed counts as that step being done unless the row's walk is saved at a function node.

**Verification:**

- `test_engine_run.py`, headless cases unchanged:
  - from the docs row, and with `R5d` `[-]` from the gates, to the statistics and the observations, then a hand-over at `R5c`; and at `R5` with `R5c` ticked;
  - a fresh `run` beside a newer review file with `R5s` open and with `R5o` open goes on with the ledger's round, and with `R5o` resolved starts the newer one; a headless drive starts the newer one at once, as before;
  - `R5o` resolved, with a digest, a run summary and a source file left uncommitted: no row run, nothing asked, every byte kept;
  - an edited review file met by the statistics row takes the start again for the same round.
- `test_terminal_observations.py`: the step landed in this call beside a newer review file, finished; an older round's resolved ledger found at the start, suspended.
- The cases that ended in `next_entry="R5s"` now go on. Each keeps its other expectations.

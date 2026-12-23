### Task 5 — Drive a docs catalog run's start and hand off at the checklist

**Goal:** Make `run_engine` run the `docs` engine's setup row from its start on every launch and then hand off to the engine session, reading and writing no ledger.

**Depends on:** Task 3, whose `run_setup` takes `SetupRequest.restart` for every docs launch: a saved park with an open question stays parked, and anything else starts at the graph's start. It raises `RecordError("no docs checklist at <path>")` for a missing checklist. Task 4, which gives `PHASE_TABLES["docs"]` as `()`, `SETUP_TABLES["docs"]` as the `docs_catalog_setup` row and `REENTRY_COMMANDS["docs"]`.

**What later tasks consume.** The hand-off is `EngineOutcome("handed_off", next_entry="checklist")`. The word is fixed, whichever entry is open and when none is, because the engine session finds the first open entry itself. Task 6's command prints it as `next: checklist`, which the watcher's parser accepts (`[A-Za-z0-9.]+`). It is never `done`, which would launch no engine session and run the end-of-run checks.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] Add `NEXT_CHECKLIST: Final = "checklist"` beside `NEXT_DONE`. In `_drive`, once every setup row of the `docs` engine has passed, return `_hand_off` with it, before `require_ledger`, the graph-change gate and the phase table.
- [ ] Make `_ledger_is_this_drives` answer `False` for the `docs` engine, whatever `flow_progress/<branch>_progress.md` holds. The gate then never runs for it, so a changed graph never parks the run. Pass `restart=True` to its setup row at every launch, and discard no other engine's walk.
- [ ] Make `_held` answer `()` for the `docs` engine without reading a ledger: the only answers this run can hold are the start's own.
- [ ] State the engine's path in the docstring: the steps it takes, the fixed hand-off word, and why no gate and no ledger check runs.
- [ ] Add cases with the engine `docs`: the hand-off at `checklist` with an open entry and with every box ticked, no ledger existing afterwards; a missing checklist raises the `RecordError` and launches nothing; a leftover ledger of another engine that records a different graph hash neither parks nor changes; a STOP narrates `/devscene:branch-start-docs-autonomous`; the kill switch stops before the setup row; an answered `docs_catalog_setup <node>` park is in `consumed`; a park holds nothing.

**Verification:**

- `devscene-flow-host/tests/test_engine_run.py` passes with every existing `task` and `user_review` case unchanged, which shows those engines start and run as before.
- The new cases assert that the checklist's bytes are the same after a stop as before it.

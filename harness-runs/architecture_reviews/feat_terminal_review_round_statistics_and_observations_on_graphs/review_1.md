# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

- **`task_5_plan.md` — say that the "landed in this call" ledger rule lives in `host`, not in the command module.** The Work bullet on `end_call` says *"The caller reads, before the drive, the header of `HEAD`'s ledger while its step is open"*. The caller is `commands/terminal_run.py` → `_observed`. Which ledger entry is the step, whether it is resolved and whose round the ledger is are harness rules over a record, and `host/terminal_observations.py` already owns them (`_STEP_ENTRIES`, `_step_landed`, `_is_active_rounds`). `.claude/context/devscene-flow-host.md` → `## The internal layers` puts *"a harness rule over it"* in `host` and leaves parsing, rendering and exit statuses to `commands`. The bullet can be built either way, since `terminal_observations.py` is a target too, so this does not block. **Fix:** name a function of `host/terminal_observations.py` that returns the open step's ledger header, or none, which `_observed` calls before the drive and passes to `end_call` unread.

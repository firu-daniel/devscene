# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_5_plan.md` — the ledger check before the drive should be a `host` function, not logic in `commands/terminal_run.py`.** The third Work bullet says *"The caller reads, before the drive, the header of `HEAD`'s ledger while its step is open"*. The caller is `commands/terminal_run.py` → `_observed`. Which entry is the round's step, and whether it is open in `HEAD`, is a harness rule over a record. `.claude/context/devscene-flow-host.md` → `## The internal layers` puts such a rule in `host`, and leaves parsing, rendering and exit statuses to `commands`. The rule already has its home in `host/terminal_observations.py` (`_STEP_ENTRIES`, `_step_landed`). The bullet can be built either way, so this is no Must Fix.
   **Fix:** say that `host/terminal_observations.py` gains the function that answers the header of `HEAD`'s ledger while its step is open, and that `terminal_run.py` only calls it before the drive and hands the value to `end_call`.

2. **`task_25_plan.md` — one citation in `docs/cli.md` loses its source and no task names it.** The paragraph opening *"A remote job passes the base profile, checked, and its checkout's `.git` stays write-denied."* cites `plugin/instructions/improvement_observations_instructions.md` for `git restore` and `git checkout` being refused. Task 19 removes that module's `## Commit mechanics`, which holds the statement, and moves the duty to `plugin/instructions/clarification_digest_instructions.md`. `.claude/context/plugin.md` → `## Verifying a change in this layer` has a change to a wire verified by the grep that re-derives its readers.
   **Fix:** add to Task 25's Work that this citation names the digest module instead.

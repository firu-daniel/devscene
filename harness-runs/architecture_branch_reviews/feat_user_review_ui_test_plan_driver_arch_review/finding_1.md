### 1. Name `EngineRequest.row_ran` in the flow host's rule on facts that pass between phases in memory

**Site:** `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → `EngineRequest` (`row_ran: bool = False`), set in `_drive` (`request = replace(request, row_ran=True)`) and read in `_run_ui_test_plan_row` (`worked_in_this_drive=request.row_ran`). The rule it breaks is in `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`, in the bullet that opens *"The records are the source of truth, re-read on every arrival, and nothing passes between phases in memory, except the two facts `run_engine` hands the fix row"*.

**Class:** Broken contract
**Failure:** If `layer-reviewer` grades a later `devscene-flow-host` change to `engine_run.py` against `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`, then it reads that `fix_unfinished` and `fixes_planned` are the only facts allowed to pass between phases in memory. It flags `EngineRequest.row_ran` as a third one and asks for it to be removed. If that is done, `run_ui_test_plan_row` always gets `worked_in_this_drive=False`, the writer's first set is always exempt from the time check, and a drive that has already run the fix row can run into the job's time limit.

**Problem.** The conventions document for the `devscene-flow-host` layer lists the exceptions to "nothing passes between phases in memory" by name. There are exactly two, `fix_unfinished` and `fixes_planned`, and both are handed to the fix row. This branch adds a third in-memory fact. `EngineRequest.row_ran` is set once any row of the table has run in this drive and is handed to the UI-test plan row as `worked_in_this_drive` (Task 9, `task_9_plan.md`; Task 7 uses it as `first_exempt=not worked_in_this_drive`). The module's own docstring was changed to match: *"Nothing passes between phases in memory but the facts `run_engine` alone sets on `EngineRequest`"*. The document that owns the rule was not changed: the branch touches no file under `.claude/`. So the state now sits somewhere the conventions document does not allow (**State placement**). The fact cannot be read from a record: it is about the drive, not about the branch. That means the right fix is to widen the rule, not to move the code.

**Fix.** In `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`, edit that one bullet and nothing else, so the exception names all three facts and who each goes to:

- Change *"except the two facts `run_engine` hands the fix row"* so the bullet says the exceptions are the facts `run_engine` sets on `EngineRequest`: the two it hands the fix row, and `row_ran`, which it hands the UI-test plan row.
- In the same sentence's list, after the `fixes_planned` clause, add a clause of the same shape: `row_ran`, whether this drive has run any row of the table, handed to the UI-test plan row as `worked_in_this_drive`.
- Add `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_run.py` → `run_ui_test_plan_row` to that bullet's provenance parenthesis, beside the existing `engine_run.py` → `EngineRequest` citation.
- Make the closing provenance line's hand-edit clause name this edit as the last one, for example *"last for the UI-test plan row's `row_ran` fact"*.

Do not change any code. `engine_run.py`'s docstring already states the wider rule.

## Disposition

**Cause:** tool-layer guard refused the write to `.claude/context/devscene-flow-host.md`, the edit this finding asks for

- **(a) Attempted:** the `Edit` tool on `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`, the bullet opening *"The records are the source of truth"*, replacing *"except the two facts `run_engine` hands the fix row**"*. No other file was touched.
- **(b) Refusal, quoted (two attempts, identical):** `Permission to use Edit has been denied because Claude Code is running in don't ask mode.`
- **(c) Why no permission entry lifts it:** the run's checked-in profile `.claude/settings.json` holds `permissions.allow` = `["Bash(bash scripts/task-offer-check.sh)"]` only; there is no `.claude/settings.local.json` or `.claude/settings.autonomous.json` in this checkout, and the machine-local run profile under `~/.local/state/devscene/run-profiles/` refused a read. The sandbox write list also denies `.claude/skills` and `.claude/hooks` in this checkout. The refusal is the tool layer's guard on `.claude/**` writes, which is evaluated ahead of the permission profile, so no `permissions.allow` entry can grant it.
- **(d) Remedy for an operator — apply in a supervised session, two replacements in `.claude/context/devscene-flow-host.md`:**
  1. In `## Records, and which one is the truth`, replace the whole bullet that opens `- **The records are the source of truth, re-read on every arrival` with:

     ```
     - **The records are the source of truth, re-read on every arrival, and nothing passes between phases in memory, except the facts `run_engine` sets on `EngineRequest` — the two it hands the fix row, and `row_ran`, which it hands the UI-test plan row**: `HarnessPredicateHost` reads `devscene.config.json` and the flow-progress ledger on every call, so a mark written mid-walk is seen at the next arrival; `open_walker` reads the configuration once, for `stateDir` only; each engine row opens its own walker and re-reads the records; the facts are `fix_unfinished`, read before the graph-change gate and before any row runs, `fixes_planned`, whether this drive ran the fix-planning row, and `row_ran`, whether this drive has run any row of the table, handed to the UI-test plan row as `worked_in_this_drive` (`devscene-flow-host/src/devscene_flow_host/host/predicates.py` → *"Both records are re-read on"*; `devscene-flow-host/src/devscene_flow_host/host/walking.py` → *"The configuration is read once here"*; `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → *"Nothing passes between phases in memory"*, `EngineRequest`; `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_run.py` → `run_ui_test_plan_row`; `devscene-flow-host/tests/test_predicates.py` → `test_the_records_are_re_read_on_every_call`).
     ```
  2. In the closing provenance line, replace `last for the fix row's `fixes_resolved` and `EngineRequest` facts._` with `last for the UI-test plan row's `row_ran` fact._`

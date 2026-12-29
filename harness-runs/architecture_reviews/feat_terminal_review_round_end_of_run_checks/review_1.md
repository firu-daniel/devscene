# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_1_plan.md` — the ledger's first line is read in `host`, with no `records` reader named.** The task has `host/round_at_work.py` hold and compare "the first line of `HEAD`'s ledger", and its `### Targets` leave out `records/ledger.py`. `.claude/context/devscene-flow-host.md` → `## The internal layers` puts reading a record into a value in `records`, and Task 2 already follows that for the ledger at another commit ("This module only compares what the reader returns and parses no ledger text"). It is not a Must Fix: the module already reads the committed ledger's bytes through `records/git_tracked.py`, no import direction is crossed, and the line is used as an opaque key.
   **Fix:** add a small reader of the committed ledger's first line to `records/ledger.py`, with its docstring rule and a case in `tests/test_ledger.py`, add both files to the task's targets, and have `round_at_work.py` call it together with `parse_ledger_header`.

2. **`task_4_plan.md` — an existing suite is wrong between Task 4 and Task 5.** Outside this review's lens, noted in passing. The `session` fixture of `devscene-flow-host/tests/test_terminal_review_round.py` asserts `not planted.checked.exists()`, so every case there that reaches the round's end fails once Task 4 lands, until Task 5 turns the assertion round. Task 5 says so; Task 4 does not name the suite.
   **Fix:** move the change of the fixture's assertion and of the affected literals into Task 4, or state in Task 4 that Task 5 repairs this suite.

## Nice to Have
1. **`task_11_plan.md`, `task_14_plan.md` — the model's comment is written before the schema's description it condenses.** `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` puts `schemas/devscene.config.schema.json` before `cli/src/config/model.ts`. Only descriptive text changes, and Task 11 quotes the wording Task 14 uses, so nothing breaks in between.

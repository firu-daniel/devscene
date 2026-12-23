# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix

1. **`task_20_plan.md` — the Verification asks the unit to run gate legs `3g` and `3a`** — offending file: `task_20_plan.md` → `**Verification:**`, first bullet. Rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, points 1 and 4.
   `commands.test` is `bash scripts/test.sh`, which runs `scripts/run-gates.sh`. That script runs these exact commands as its legs: `npm run validate:graphscene-schema` is `3g` and `npm run validate:config` is `3a`. Point 4 bars a plan from naming a gate script the configured test command runs; the legs run once, in the Run gates phase. Editing `package.json` does not make a leg the unit's own test file. `validate:config` also validates `examples/devscene.config.json` against the schema, so it does not check the edited `description` text. Confirmed by reading both scripts and `package.json`; neither command was run.
   **Raised against:** "`npm run validate:graphscene-schema` and `npm run validate:config` pass."
   **Must hold:** No Verification bullet of Task 20 asks the unit to run a command that `scripts/run-gates.sh` runs as a gate leg.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 20's bullet "`npm run validate:graphscene-schema` and `npm run validate:config` pass", then the unit runs gate legs `3g` and `3a`, which the test-run rule forbids outside the Run gates round.
   **Fix:** Replace the first Verification bullet with checks made by reading: `package.json` → `validate:graphscene-schema` holds one `-d cli/templates/scripts/flows/user_review_docs_survey.graph.json`, directly before the `user_review_branch_statistics.graph.json` one; `jq empty` on `package.json` and on `schemas/devscene.config.schema.json` each exits zero; and `git diff schemas/devscene.config.schema.json` shows only the `description` of `scriptDrivenPlanning` changed. State that legs `3a` and `3g` are left to the Run gates phase.

## Should Fix

1. **No task updates the narration-prefix list in `commands/run_driver.py`** — `task_11_plan.md`. The module docstring of `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` lists every row's prefix (*"`[roundgates-drive] ` for the round's Run gates row, `[roundstats-drive] ` for the round's statistics row"*). Task 11 adds `[rounddocs-drive] ` in `phases.py` without naming this file as a target, so the list goes out of date. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` has each row's lines narrated under its phase prefix. Add the file to Task 11's targets, docstring only, with the prefix between the two quoted.
2. **`INDEX.md` has an owner that the task does not name** — `task_7_plan.md`. `unfinished_docs_paths` returns `INDEX.md` when `docs.root` is the repository root. The name is `INDEX_FILENAME` in `devscene-flow-host/src/devscene_flow_host/host/docs_target_list.py`, and `.claude/context/devscene-flow-host.md` → `## Shared code and constants` has other modules import such a name from its owner. Say that `open_docs_step.py` imports it.

## Nice to Have

1. **The opening of the new test-support module is not stated** — `task_14_plan.md`. `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` has a test-support module open with *"The rule this module exists to enforce"*. The task says only what the docstring of `review_docs_drive_run.py` leaves out.

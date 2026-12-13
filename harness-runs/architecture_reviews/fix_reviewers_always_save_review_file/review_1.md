# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_29_plan.md` — the README's layer table and module list are still not named by a Work bullet** (raised in round 0 as advisory). `devscene-flow-host/README.md` → `## The layers` names `FLIP_REVIEW_ENTRY` and `PASS_QUESTIONS_OUTCOME` in its `host` row, and `is_tracked` and `committed_text` in its `records` row, where Task 19 adds `committed_files`. The task's verification pattern has only the lower-case `flip_review_entry`, so `FLIP_REVIEW_ENTRY` would survive it. This text only describes the package, so no step fails. Rule source: `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` (a renamed or removed name is followed to every file that quotes it).
2. **`task_16_plan.md` — two autonomous forks keep the old no-op sentence for the mark-pass call.** `plugin/instructions/plan_orchestration_instructions_autonomous.md` and `plugin/instructions/user_review_fixes_instructions_autonomous.md`, each under `<commit_call>` → **A no-commit return does nothing beyond what the wrapper states.**, say an already-`[x]` `ui_test_pass` call answers `noop:`. After Tasks 1 and 16 the flow always passes `--extra`, and an already-`[x]` entry then commits a changed file or exits 3. No task names either sentence. The exit-3 half of the same bullet still routes the call correctly, so no step fails. Rule source: `.claude/context/plugin.md` → `## Verifying a change in this layer` (a wire change is verified by the grep that re-derives its readers).

## Nice to Have
1. **`task_24_plan.md`, `task_34_plan.md` — the clean index text is written twice in one test suite.** Task 34 adds `CLEAN_REVIEW_INDEX` to `devscene-flow-host/tests/drive_scripts.py`, and Task 24 has `fake_planning_agent.py` write the same shape from its own text. One literal, imported by the other module, keeps the two from drifting. Rule source: `.claude/context/conventions.md` → `### Where a new responsibility goes` (*"Before adding a copy of anything, grep for it."*).

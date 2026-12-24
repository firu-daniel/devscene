# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_8_plan.md` and `task_9_plan.md` — the two new suites are not told to open with their rule.** Both tasks add a test file (`cli/test/removed-setting.test.mjs`, `cli/test/config-set-removed-setting.test.mjs`) and list its cases, but neither calls out the header. `.claude/context/conventions.md` → `## The testing bar` requires that a test file *"opens with the rule it exists to enforce"*, stated before any case and naming documented behaviour it leaves uncovered.
   **Fix:** add to each suite's Work bullet that the file opens with that header.

2. **`task_18_plan.md` and `task_20_plan.md` — the deferred removal of the engine-session fallback cites no numbered item.** Both record that a later branch removes the fallback and the hand-offs. `.claude/context/conventions.md` → `## Documents of record` says a deferral cites a numbered roadmap item with a row in `docs/development.md` → `## 6. The roadmap this tree defers to`. Task 20 does keep the work visible, in the open `ROADMAP.md` row *Script-driven autonomous flow*, and `docs/flow-graph-walker.md` already uses the unnumbered form (*"is a later branch"*).
   **Fix:** have Task 18's new entry point at that `ROADMAP.md` row by name, or at a numbered item if one covers it.

## Nice to Have

1. **`task_9_plan.md` — the `config` help text.** `cli/src/commands/config.ts` → `CONFIG_USAGE` lists when `set` refuses and writes nothing. The task updates the module header and `set`'s comment, but not this list, which will lack the new refusal.

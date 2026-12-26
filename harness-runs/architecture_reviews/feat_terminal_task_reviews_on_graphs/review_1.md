# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_19_plan.md` — a `general` task deletes a file under the `plugin` layer's path, and its justification does not name the rule it departs from.** Rule source: `.claude/context/conventions.md` → `## The layers`: *"A change whose files sit under another layer's path belongs to that layer, never to `general`."* The target is `plugin/instructions/run_reports.md` (deleted). Carried over from round 0; the text is unchanged.
   The stated reason, *"Neither half can land alone"*, holds. `cli/test/agent-return-schemas.test.mjs` → `checkRoster` fails both when a listed file does not name the module and when a naming file is not listed. The header of `cli/test/main-repo-resolution-corpus.test.mjs` says a plugin change *"moves a carrier and its roster entry together, in one unit"*. Both are registered tree guards over `plugin/**/*.md` and `docs/instruction-files.md`, so a split in either order leaves a unit with a failing guard. This was confirmed by reading the tests, not by running them.
   No wrong result follows: a catch-all dispatch reads every layer's rules and applies each to that layer's files (`plugin/agents/layer-implementer.md` → `## Catch-all layer additions`). The failure sentence cannot be completed, so this is not a Must Fix.
   **Fix:** in **Why one task holds both files.**, name the `conventions.md` rule being departed from, and say that the exception covers this one deletion.

## Nice to Have

1. **`task_10_plan.md`, `task_11_plan.md`, `task_12_plan.md` — the header of each new suite is not called out.** `.claude/context/conventions.md` → `## The testing bar` requires a new Python test file to open with a module docstring beginning *"The rule this file exists to enforce"*. Task 12 names its docstring for another purpose, and Tasks 10 and 11 name none. The implementer reads the rule in the conventions document anyway.

# Architecture review — round 3

verdict: PASS
review_mode: converging

## Should Fix
- **`task_20_plan.md` — no task records that the tick undo has two homes, or where they differ on purpose.** Task 2 states the undo in step 4 of `plugin/instructions/prompt_injection_screen.md`, and Task 5 implements it in `devscene-flow-host/src/devscene_flow_host/host/catalog_ticks.py`. This round's change makes them differ: the engine session sees only the `HEAD` box lines its `grep` pattern admits, so a committed tick on a line outside that shape (a space in the path, for example) is opened there, while Task 5 keeps it by digest or `key`. Task 20's bullet for `docs/instruction-files.md` covers only `### The docs-catalog loop`. `.claude/context/plugin.md` → `## Writing agent prose` keeps maintainer reasoning out of the instruction file, so its place is `docs/instruction-files.md` → `## 8. The prompt-injection screen`. Have Task 20 add one bullet there: why the undo comes before the commit of step 4, why the session lists the ticks through a filter and the Python does not need to, and that a change to either matching rule is checked against the other.

### 1. Name the round's docs row in the run driver's narration rule

**Site:** `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` → module docstring, *"The rule:"*, the sentence opening *"Narration is appended to `--log`: a row's lines under its phase's prefix"*, at *"`[roundgates-drive] ` for the round's Run gates row, `[roundstats-drive] ` for the round's statistics row"*.

**Problem.** That sentence lists the prefix of every row of both engines. This branch adds `REVIEW_DOCS_PHASE`, narrating `[rounddocs-drive] `, to the `user_review` table (`devscene-flow-host/src/devscene_flow_host/host/phases.py`), between the Run gates row and the statistics row, but does not change this module. The list therefore leaves out one row. `devscene-flow-host/README.md` carries the same list twice and was updated in both places, so the module and its README now disagree.

**Rule.** `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: a module states the rule it holds in its docstring under *"The rule:"*, and a drive narrates each row's lines under its phase prefix, citing this module.

**Grade.** Should Fix: a docstring is never a Must Fix on its own, and the narration itself is correct, since the prefix comes from the phase table.

**Fix.** In that sentence, between the entry for `[roundgates-drive] ` and the entry for `[roundstats-drive] `, add: `` `[rounddocs-drive] ` for the round's docs row, ``. Re-wrap the lines to the package's 100-column limit. Change nothing else in the module.

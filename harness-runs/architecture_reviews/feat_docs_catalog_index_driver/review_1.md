# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_7_plan.md` copies `dispatch_block`'s cut-and-count check instead of sharing it** — `.claude/context/conventions.md` → `### Where a new responsibility goes` (*"Before adding a copy of anything, grep for it"*). The bullet *"A heading that carries a block count other than one is a `ValueError` in the wording of `dispatch_block`"* repeats in `catalog_dispatch.py` the parse, read, count check and message of `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py` → `dispatch_block`, which `catalog_dispatch.py` already imports. `dispatch_block` takes a graph node, so it cannot be called for a source no node names. Split out of it a function that takes the source string, have `dispatch_block` call it, import it in `catalog_dispatch.py`, and add `docs_survey_dispatch.py` to the task's `### Targets`.

## Nice to Have
1. **`task_6_plan.md` leaves one existing copy of the index path rule** — `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py` → `_section` builds `PurePosixPath(docs_root) / INDEX_FILENAME` itself. The copy predates this plan. Once `index_path` is public in `host/docs_target_edits.py`, from which that module already imports, `_section` can call it.

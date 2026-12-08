# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_11_plan.md` — `_held` gets a second copy of the "generating entry is open" test.** The task applies, in `host/engine_run.py` → `_held`, "the same test `decide_loop_entry` makes before it reads the pairs", reading `read_ledger_entries` and `RESOLVED_VALUES` itself. `host/loop_entry.py` already makes that test privately (`_ledger_mark`, then `not in RESOLVED_VALUES`). So the definition of an open entry would live in two `host` modules that can drift: `decide_loop_entry`'s handling of a `[-]` generating entry is one case they could disagree on. `.claude/context/conventions.md` → `### Where a new responsibility goes` says *"A responsibility that already has a home does not get a second one"* and *"Before adding a copy of anything, grep for it."* Both modules are in `host`, so no layer boundary is crossed, and the failure sentence cannot be completed today. That makes this a Should Fix, not a Must Fix.
   **Fix:** In `host/loop_entry.py`, expose one public predicate, for example `review_entry_open(repo_root, state_dir, branch, generator) -> bool`. Have `decide_loop_entry` use it, call it from `_held`, and add `host/loop_entry.py` (code, not only its docstring) to Task 11's targets.

## Nice to Have

1. **`task_5_plan.md` / `task_16_plan.md` — the configuration key's description changes in the consumer before the contract.** Task 5 (`cli`) rewrites the `scriptDrivenPlanning` doc comment in `cli/src/config/model.ts`. Task 16 (`general`) only later rewrites `schemas/devscene.config.schema.json` → `execution.scriptDrivenPlanning.description`, the source that comment condenses. `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` item 1 orders a configuration key's four places schema first. Only description text moves and the key's shape does not change, so nothing breaks between the two commits. Moving the `model.ts` comment edit into Task 16 would keep schema-first order and keep the four places in one unit.

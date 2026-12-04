### 2. The docs engine, which records nothing, would re-screen its checklist without end in the cycle `ScreenFunctions` says it supports

**File:** `devscene-flow-host/src/devscene_flow_host/host/screen_functions.py` (module docstring) — "row writes nothing and answers `recorded`"

The setup cycle `screen_plan` → `screen_review` → `screen_verdict` → `record_screened` → `commit_screened` → `screen_plan` terminates without a counter for one reason. `docs/flow-graph-walker.md` → `### The setup row runs first` states it: "every `SAFE` is in the ledger before `plan` runs again". That holds only for an engine whose `SAFE` pairs `plan` reads back. `prompt-injection-screen.sh` → **PLAN** reads the SAFE record for "(task, user_review)" only, and `host/screen_record.py` → `SCREEN_ENTRIES` has no `docs` row, because "The docs engine has no row: it records nothing".

`ScreenFunctions` is built engine-parameterised, so that the docs and user-review engines can later "build their own setup rows on the same nodes" (story index → **Engine as a parameter.**). Its docstring presents the docs case as handled: "an engine with no `SCREEN_ENTRIES` row writes nothing and answers `recorded`", and `commit_screened` "An engine with no row answers `committed` and calls nothing". Here is what an implementer of the docs engine's setup row gets if they reuse `task_setup`'s cycle as that docstring invites:

- `plan` lists the checklist as `screen`.
- The reviewer passes it, `record_screened` writes nothing, and `plan` lists it as `screen` again.
- The drive re-dispatches `prompt-injection-reviewer` over the same checklist until `planning_limits()`'s dispatch cap stops it.

No docs row exists on this branch, so no run fails today. The hazard is the docstring, which states support that the cycle cannot give.

**Fix:** add this bullet to the module docstring's `Deliberately not covered:` list in `devscene-flow-host/src/devscene_flow_host/host/screen_functions.py`, after the `pis_park_write` bullet:

```
- An engine with no `SCREEN_ENTRIES` row (`docs`) in the setup graph's cycle: `record_screened`
  writes nothing that `plan` reads back, so `plan` lists the same file as `screen` on every pass
  and the cycle ends only at the dispatch cap. Such an engine's setup row needs its own exit from
  the cycle; `task_setup`'s graph is built for the `task` engine.
```

This is a docstring-only edit. It creates and edits no test file, so the fix runs no test file of its own, only the tree guards its change selects.

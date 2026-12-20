### 1. The flow host's README still says nothing passes between rows in memory, while the same README now documents `EngineRequest.row_ran`

**File:** `devscene-flow-host/README.md` → **The run driver.** paragraph — "Nothing passes between rows in memory: each opens its own walker and re-reads the records." (line 47 as a navigation hint)

**Problem.** This branch adds a third fact that `run_engine` passes between rows in memory: `EngineRequest.row_ran`. It tells the UI-test plan row whether any row ran earlier in the same drive (`devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → `_drive`, "request = replace(request, row_ran=True)", read in `_run_ui_test_plan_row` as `worked_in_this_drive=request.row_ran`). The branch updated the module's own docstring to match: *"Nothing passes between phases in memory but the facts `run_engine` alone sets on `EngineRequest`"*. It also documents `row_ran` in this README's own **A user-review round's UI-test plan update.** → **The time check** bullet: "unless an earlier row ran in the same drive (`EngineRequest.row_ran`)".

The README's **The run driver.** paragraph still states the old rule without qualification. The README now contradicts itself, and it contradicts the module it describes. The sentence was already loose before this branch (`fix_unfinished` and `fixes_planned`), but this branch's Task 12 rewrote this README and added a third exception without correcting it. This is a package README read by people, and it gives no step that fails, so it is a Should Fix, not a Must Fix.

**Fix.** In `devscene-flow-host/README.md` → **The run driver.**, replace the sentence

```
Nothing passes between rows in memory: each opens its own walker and re-reads the records.
```

with

```
Nothing passes between rows in memory but the facts `run_engine` alone sets on `EngineRequest` — `fix_unfinished` and `fixes_planned`, which it hands the fix row, and `row_ran`, which it hands the UI-test plan row: each row opens its own walker and re-reads the records.
```

Change nothing else in the paragraph. The fix edits no test file; it runs the tree guards its change selects.

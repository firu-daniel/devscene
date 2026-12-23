### Task 2 — End the screen's cycle for an engine with no ledger

**Goal:** Make `ScreenFunctions` remember, for the length of one drive, which file contents the reviewer passed, so the screen's cycle ends for an engine that has no ledger to record them in.

**Background.** `prompt-injection-screen.sh plan --engine docs` lists the checklist as `screen` on every call, because it reads passed files from a ledger and the `docs` engine has none. The graph returns to `screen_plan` after each pass, so today the cycle would dispatch the reviewer without end. The module's docstring records this under *"Deliberately not covered"*. The `docs` engine is the one engine with no row in `host/screen_record.py` → `SCREEN_ENTRIES`.

**Where this task stops.** It changes the functions only. The engine that uses them is registered in Task 4 and driven in Task 5.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/screen_functions.py`
- `devscene-flow-host/tests/test_screen_functions.py`

**Work:**

- [ ] Add to `ScreenState` a set of the `ScreenTarget` pairs passed in this drive, empty at construction. For an engine with no `SCREEN_ENTRIES` row, `record_screened` adds the `SAFE` pair to it, still writes no file and still answers `recorded`. For the other engines the set stays empty.
- [ ] In `screen_plan`, for such an engine, ignore each `screen` line whose path and sha are both in the set. With none left, answer `clear` and set no target; otherwise target the first one left. An `unsafe` summary is answered as today.
- [ ] In `commit_rescreened`, for such an engine, read the plan the same way: a `screen` line not in the set answers `changed`. The paths checked for an edit are those of the `safe` lines and of the passed `screen` lines. The commit stays one `rescreened-input` commit with a `--path` per modified path and `--push`.
- [ ] Update the docstring's rules, and replace the *"An engine with no `SCREEN_ENTRIES` row"* item with what now holds: the set lives for one drive, so each launch screens the file again.
- [ ] Add cases to `test_screen_functions.py` with `engine="docs"`: a passed pair makes the next plan `clear`; the same path with another sha is targeted again; `commit_rescreened` answers `changed` for a sha not passed; it commits an edited, tracked, passed file by its path; it answers `clean` for an unmodified one. Add one case that a `task` engine's plan still answers `screen` for a pair its ledger does not hold.

**Verification:**

- `devscene-flow-host/tests/test_screen_functions.py` passes, the existing cases for the `task` engine and for `docs` writing no ledger unchanged.
- An edit made between the verdict and `commit_rescreened` is never committed unscreened: the `changed` case above shows it.

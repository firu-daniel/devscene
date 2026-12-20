# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_4_plan.md` — the Verification runs gate 6a's script.** Rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, points 1 and 4 (*"No `**Verification:**` bullet, finding fix or sub-step names `<test_cmd>`, a gate script, or a test file the unit neither creates nor edits"*).
   `commands.test` is `bash scripts/test.sh`, which runs `scripts/run-gates.sh`, which runs `scripts/check-machine-paths.sh` as gate 6a (`gate_report "6a no machine paths" bash scripts/check-machine-paths.sh`). The task edits that script, but point 3's allowance covers a unit's own test files only, never a gate script. `plugin/agents/layer-implementer.md` → **What you run, in every mode.** tells the implementer not to carry such a bullet out, so this check would not happen in the unit.
   **Raised against:** "In this checkout, `bash scripts/check-machine-paths.sh` prints no line for `.claude/settings.autonomous.json` or for a path `git check-ignore` reports."
   **Must hold:** No `**Verification:**` or `**Work:**` bullet in `task_4_plan.md` asks the unit to run a gate script. The exclusion of the permission profile and of ignored files is checked by reading the module or by Task 5's suite.
   **Class:** Wrong build
   **Failure:** If the implementer carries out Task 4's bullet "In this checkout, `bash scripts/check-machine-paths.sh` prints no line …", then the unit runs a gate script that `commands.test` runs, which the test-run rule forbids.
   **Fix:** In `task_4_plan.md` → `**Verification:**`, replace the first bullet with a check made by reading: `scripts/lib/machine-paths.mjs` builds its file list only from the `git ls-files` call the contract states, and drops `.claude/settings.autonomous.json` at the checkout root in the one function both modes use. Say that Task 5's `cli/test/check-machine-paths.test.mjs` proves both exclusions in throwaway repositories, and that gate 6a itself runs in the Run gates phase. Keep the other two bullets.

## Nice to Have
1. **`task_4_plan.md` — name the existing path rewriter in the new module's header.** `devscene-flow-host/src/devscene_flow_host/records/machine_paths.py` (`rewrite_machine_paths`) already turns a worktree path into a repo-relative one and a home path into `~`, for text the flow host is about to commit. A separate module is justified here: the script works on whole files as bytes, uses a different boundary rule, and must run without the provisioned Python environment. `.claude/context/conventions.md` → `### Where a new responsibility goes` says a responsibility with a home does not get a second one, so one header sentence in `scripts/lib/machine-paths.mjs` naming the other rewriter and this difference would stop a later reader from merging the two or treating one as a stray copy.

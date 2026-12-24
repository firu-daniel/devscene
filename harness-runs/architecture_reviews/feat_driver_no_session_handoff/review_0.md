# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_4_plan.md` has a flow function start a run-copy script, which the layer's rule forbids, and does not address the conflict** — target file: `task_4_plan.md`. Rule: `.claude/context/devscene-flow-host.md` → `## Errors`, first bullet: *"Its commit wrapper, scripts and trusted paths come from the main checkout, never the run copy"*, "its" being a function in a flow's function table.
   `run_gate_round` is such a function (`devscene-flow-host/src/devscene_flow_host/host/run_gates.py` → `RUN_GATE_ROUND`, `RunGatesFunctions`). Today it keeps the rule: `host/gate_round.py` starts only the main checkout's launcher, and its docstring says *"The run copy's `run-test-suite.sh` is never run here, in any form"*. Task 4 reverses that, and asks for the docstring to be rewritten, but never names the conventions rule it departs from, what licenses the departure, or why the rule's own route cannot be taken.
   That route does not work as the script stands: `cli/templates/scripts/run-test-suite.sh` takes its root from its own location (`root="$(hr_script_root "$script_dir")"`), so the main checkout's copy would run the gates on the main checkout's tree, not the run's. `plugin/agents/layer-implementer.md` → **Plan-deviation handling.** tells the implementer to build the conventions document's version where a plan disagrees with it, so the silence decides what gets built. (Confirmed by reading these files; no probe was run.)
   **Raised against:** "Start `bash <worktree>/<main checkout's scriptsDir>/run-test-suite.sh <label>` as one argument vector with no shell"
   **Must hold:** Task 4 either starts no script from the run copy, or names the conventions rule it departs from, limits the departure to this one script on the launcher's `in-session` answer, cites the decision that licenses it, and says why the main checkout's copy cannot be used.
   **Class:** Broken contract
   **Failure:** If the layer-implementer does Task 4's step "Start `bash <worktree>/<main checkout's scriptsDir>/run-test-suite.sh <label>`", then it either lands a flow function that runs a run-copy script against `.claude/context/devscene-flow-host.md` → `## Errors`, or follows its own deviation rule and starts the main checkout's copy, whose gates then grade the main checkout's tree instead of the run's.
   **Fix:** In `task_4_plan.md`, under **The security rule this task holds.**, add the departure explicitly:
   - It departs from `.claude/context/devscene-flow-host.md` → `## Errors` (*"scripts and trusted paths come from the main checkout, never the run copy"*) for `run-test-suite.sh` alone, and only after the main checkout's launcher answered `in-session`. The launcher, the scripts directory's name and every other script still come from the main checkout.
   - The licence is the task prompt's decision of 2026-12-19: with the sandbox off, the driver runs the gates itself, unsandboxed.
   - The main checkout's copy cannot serve, because `run-test-suite.sh` resolves its root from its own location and would gate the main checkout.
   - The rewritten `gate_round.py` docstring states this one exception and its bound.

   Do not add the conventions document to any task's targets: `plugin/agents/task-plan-writer.md` → **Conventions-document prohibition** bars it. Return the falsified rule as a `stale-rule` entry in `corpus_staleness`, naming the exception the restatement needs.

## Should Fix
1. **`task_9_plan.md` and `task_10_plan.md` do not call out the new modules' docstrings** — `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, the row for a module under `devscene-flow-host/src/devscene_flow_host/`, requires *"a docstring stating its rule and what it leaves out"*. Task 7 names it for `ledger_skips.py`; Task 9 does not for `docs_phase_off.py`, nor Task 10 for `docs_phase_off_park.py`. Task 14 then tells its implementer to write the README from those docstrings. Add one clause to each task.

## Nice to Have
1. **`task_7_plan.md` spells the ledger's literals without naming their owner** — `ledger_skips.py` rewrites marks and the `- phases:` / `- remote-skipped:` lines. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` has other modules import such literals from the module that owns them. Name `records/ledger.py` → `OPEN_MARK`, `SKIPPED_MARK`, `RUN_MODE_HEADING`, `PHASES_PREFIX`, `REMOTE_SKIPPED_PREFIX` and `NO_REMOTE_SKIP`.

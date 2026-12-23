# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_3_plan.md` puts a checklist path only one module uses into the shared `records/branch_artifacts.py`** — target file: `harness-runs/task_plans/feat_docs_catalog_setup_driver/task_3_plan.md`. Rule violated: `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: *"A branch run-artifact name in the state directory that more than one module uses is owned by `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py` and imported from there; a name one module alone uses stays in that module"*.
   The task adds `DOCS_CHECKLIST` to `records/branch_artifacts.py`, but its only reader in the whole plan is `check_docs_checklist` in `host/setup_functions.py`. `host/setup_run.py` takes the path from the node's `launch_result` detail, `host/engine_run.py` (Task 5) hands off with a fixed word and reads no checklist, and `commands/run_driver.py` (Task 6) only prints the raised cause. `branch_artifacts.py`'s own docstring lists *"A name read or written by one module alone, which stays in that module"* under *"Deliberately not covered"*. No current name there covers this path: `DOCS_TARGETS` is the `_doc_targets.md` list.
   **Raised against:** "Add `DOCS_CHECKLIST: Final = "{state_dir}/docs_catalog/{branch}_docs.md"` to `records/branch_artifacts.py`"
   **Must hold:** The checklist's path template is a `Final` in the one module that uses it, and `records/branch_artifacts.py` gains no name that a single module uses.
   **Class:** Broken contract
   **Failure:** If the implementer does Task 3's first Work bullet, then `records/branch_artifacts.py` holds `DOCS_CHECKLIST`, which a grep of `devscene-flow-host/src` and `devscene-run-report/src` shows only `host/setup_functions.py` importing, against the module's stated ownership rule.
   **Fix:** In Task 3's first Work bullet, define `DOCS_CHECKLIST` in `host/setup_functions.py` beside `CHECK_DOCS_CHECKLIST`, and name `plugin/commands/branch-start-docs-autonomous.md` as its source in that module's docstring. Remove `records/branch_artifacts.py` and `tests/test_branch_artifacts.py` from `### Targets`, from the Work bullet and from `**Verification:**`. The literal path is already covered by the `missing`-with-its-path case planned for `tests/test_setup_functions.py`. `DOCS_ENGINE` in `records/ledger.py` stays as planned: several modules use it.

## Should Fix
1. **`task_15_plan.md` asks `docs/instruction-files.md` to list a file this branch does not create.** The bullet "add the graph and its copy under `scripts/flows/` to the citers of `plugin/instructions/prompt_injection_screen.md`" names `scripts/flows/docs_catalog_setup.graph.json`. The story's `## Context` says those copies are re-rendered in a separate commit after the merge, so the task's own check "Every file, symbol and test the new text names exists" cannot hold for that path on the branch. State in the task that this one path is exempt from the check until the re-render, or list only the shipped graph and leave the copy's line to the re-render commit.

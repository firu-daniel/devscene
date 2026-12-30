# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_5_plan.md` — the park point's section is judged from the working tree, not from `HEAD`.** Condition 2 reads the story index as `HEAD` holds it, but condition 3 reads `task_<K>_plan.md` through `read_workflow_change(path)`, which Task 2 defines over a file on disk. `.claude/context/devscene-run-report.md` → `## Records, and how one is read` says a committed artifact is read at `HEAD` through `devscene_flow_host.records.git_tracked`. The existing readers of `records/task_run_review.py` (`_assumptions`, `_manual_setup`) also read the disk, so this adds to an existing departure and is not a new kind of one. A text-taking form of the reader in `records/workflow_change.py`, called by the path form, would let Task 5 pass `committed_text`'s result while `_escalate` keeps reading the file.

2. **`task_4_plan.md` — nothing ties the reader's lead text to the template that writes it.** `listed_causes` matches ` blocked. Blocked: `, but the ` blocked.` part stays in `devscene-flow-host/src/devscene_flow_host/host/test_round_templates/merged_index.md`, and `test_blocked_tests.py` reads back a hand-written index of that shape. A rewording of the template would leave the reader finding no cause while its own suite passes. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` gives an in-record literal one owner. One case in `devscene-flow-host/tests/test_test_findings.py` that passes `merged_index_text`'s output to `listed_causes` would hold the two together; that file would join the task's `### Targets`.

3. **`task_2_plan.md`, `task_3_plan.md`, `task_4_plan.md` — the flow host README's `records` row is not updated.** The `records` row of the layer table in `devscene-flow-host/README.md` lists the package's readers by name and module. The plan adds `read_workflow_change` and `WORKFLOW_CHANGE_HEADING` (`records/workflow_change.py`), `has_unpushed_commits` (`records/git_tracked.py`) and the three functions of `records/blocked_tests.py`. Task 2 does not target the README, and Tasks 3 and 4 name other passages of it. No conventions document requires the entry, so this is a description left incomplete.

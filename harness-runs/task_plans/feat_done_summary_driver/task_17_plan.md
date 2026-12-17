### Task 17 — Describe the run-complete row in the flow host's README

**Goal:** Bring `devscene-flow-host/README.md` in step with the run-complete row and the observations put-back. The table gains its eleventh row, its modules join the `host` list, check 11 names its function table, and the `--log` row names its prefix.

**Depends on:** Tasks 5–14, which add, under `devscene-flow-host/src/devscene_flow_host/host/`:
- `completion_check.py` (`check_completion`, `completion_detail`);
- `run_complete_park.py` (`incomplete_park`, the template `run_complete_templates/incomplete_park.md`);
- `summary_script.py` (`write_summary`, running the main checkout's `run-summary.sh write <branch>`);
- `run_complete_step.py` (`RunCompleteFunctions`, `RUN_COMPLETE_FUNCTIONS`);
- `run_complete_run.py` (`run_run_complete_row`);
- `phases.py` → `RUN_COMPLETE_PHASE`, flow `task_run_complete`, owning `D`, narrating `[complete-drive] ` and last in `PHASE_TABLES["task"]`;
- `observations.py` → `Observations.put_back`, which `finish` and the closing step's commit call after a refusal.

This task documents them and changes no code.

**Story-wide facts this task acts on.**
- The row runs the completion check and, on a pass, writes the run summary by script and commits it with `D` ticked in one commit. A failed write or commit is logged and `D` is ticked alone. A failed check parks with `D` open. With `D` ticked the drive hands off `done`.
- A README in this tree states facts with their source anchors, and no line numbers (`.claude/context/plugin.md` → `## Citation`, which the repository's prose follows).

### Targets

- `devscene-flow-host/README.md`: the `host` bullet of its layer list, **The phase table.**, **Check 11.**, and the `--log` row of the command-line table.

**Work:**

- [ ] The `host` bullet: name `host/completion_check.py`, `host/run_complete_park.py`, `host/summary_script.py`, `host/run_complete_step.py` and `host/run_complete_run.py`, each with a clause on what it holds, in the bullet's existing form. Add `Observations.put_back` to the clause on `host/observations.py`.
- [ ] **The phase table.**: extend the task engine's row list with `task_run_complete`, owning `D`, last. Replace any sentence saying the drive hands off at `D` with one saying that, with `D` ticked, it hands off `done`.
- [ ] **Check 11.**: add `cli/templates/scripts/flows/task_run_complete.graph.json` to `host/run_complete_step.py` → `RUN_COMPLETE_FUNCTIONS` beside the digest graph's pair.
- [ ] The `--log` row: add *"`[complete-drive] ` for the run-complete row"* after the clarification-digest row's prefix.
- [ ] Before saving, `grep -n "task_clarification_digest" devscene-flow-host/README.md` and confirm `task_run_complete` appears beside each place that lists the digest row as a row of the table.

**Verification:**

- `grep -c "task_run_complete" devscene-flow-host/README.md` is at least the number of places the previous step found, and `grep -n "hand.* off at \`D\`" devscene-flow-host/README.md` prints nothing.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.

**Deviations from plan:**
- The grep step found `task_clarification_digest` listed as a table row in **Check 15.** too, so that paragraph gained `D` among the template ids and `task_run_complete` among the graphs.
- `## The layers` → the `host` row's name list gained the five new modules' names and `RUN_COMPLETE_PHASE`, which the plan's Targets did not name; left out, that row would no longer list every `host` module.
- Inside the `host` bullet, the `host/single_row.py` and `host/entry_ticks.py` clauses now count the run-complete row among the rows that share them ("four rows"), since `run_complete_run.py` and `run_complete_step.py` use both.
- **The phase table.** also gained the run-complete row's resolution check (`_function_row_resolved` over `D`, matching `host/engine_run.py`) and one clause stating what the row does, from the story-wide facts.

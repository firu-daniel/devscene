### Task 16 — Restate the flow host's README and module docstrings without the run mode

**Goal:** `devscene-flow-host/README.md` and the four host module docstrings that still describe the task prompt's run mode describe what the package now does:
- the predicate host answers `phase_<p>_off` and `ledger_<p1|p2|p3>_skipped` only;
- `devscene-flow-walker` takes no `--skipped`;
- the ledger readers read the planning marks, the entries and the graph hash;
- the hand-off carries no `📌 Run mode:` line.

GraphScene's own "run mode" (its execution mode, `graphscene/src/graphscene/engine/run_loop.py`) is a different thing and stays wherever the README names it.

**Depends on:**
- Task 11: `--skipped` removed from `commands/arguments.py`, and refused as an unknown flag.
- Task 13: `HarnessPredicateHost` answers `phase_<p>_off` and Task 19's `ledger_<p1|p2|p3>_skipped` only, and `open_walker(repo_root, branch, graph)` lost its keyword. `ledger_<entry>_skipped` is true when the ledger marks that planning entry `[-]`, and false otherwise or when no ledger exists.
- Task 14: no `📌 Run mode:` line, and `ui_test: skipped — P2 was seeded [-] when the ledger was created` for a `P2` `[-]` with `qa` on.
- Task 15: `read_run_mode` and `read_run_mode_entries` deleted, and `RUN_MODE_HEADING` kept.

This task changes no code.

### Targets

- `devscene-flow-host/README.md`
- `devscene-flow-host/src/devscene_flow_host/host/graph_change.py` (docstring only)
- `devscene-flow-host/src/devscene_flow_host/host/phases.py` (docstring of `table_graph_files` only)
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` (docstring only)
- `devscene-flow-host/src/devscene_flow_host/host/setup_run.py` (docstring only)

**Work:**

- [ ] **README: what it reads and answers.**
  - The opening paragraph's "answers the planning graph's phase and run-mode predicates" becomes "answers the planning graph's phase predicates".
  - The `records` row of `## The layers` drops `read_run_mode` and `read_run_mode_entries` from its list.
  - The **Records.** paragraph drops the `read_run_mode` sentences and their `fw_run_mode_skipped` citation.
  - The **Predicates.** paragraph replaces `run_mode_skips_<id>` with `ledger_<p1|p2|p3>_skipped`, true when the ledger already marks that planning entry `[-]` and false when no ledger exists, and drops "an unresolved run mode". Its "a ledger written mid-walk is seen at the next one" stays, now about the planning marks.
  - Drop the later `read_run_mode_entries` clause.
  - In the graph-hash paragraph, "(`table_graph_files`, whichever phase the run mode skips)" becomes "(`table_graph_files`, whichever phase `phases.*` skips)". The `## Run mode` section name stays, since the heading is kept.
- [ ] **README: the command line and its differences.**
  - Remove `[--skipped <ids|none>]` from the `start` and `next` usage lines, and delete the `--skipped` row of the flag table.
  - In `## Differences from flow-walker.sh`, delete **The run-mode refusal.** entry.
  - Under **Chosen**, add one entry stating that `--skipped`, which `flow-walker.sh` took for the run mode's skipped ids, is not a flag, because the run mode was removed. It is refused as any flag the verb lacks is, and it moves `tests/test_arguments.py`.
  - Where the hand-off's narration is described, drop the `📌 Run mode:` line and add the seeded-`P2` UI-test line.
  - **Deviations from plan:** `devscene-flow-host/README.md` describes no hand-off narration: `grep -n -E '📌|ui_test:|Done summary|Dispatch additions'` over it found no line naming the Done summary or its `📌` lines, so no `📌 Run mode:` line was there to drop and no seeded-`P2` line was added. That narration's description stays in `host/run_exits.py`'s docstring, which Task 14 already restated.
- [ ] **The four docstrings.**
  - `host/graph_change.py`: the **Deliberately not covered** bullet "The run-mode skips: every graph of the table is hashed, whichever phase the run mode skips." becomes "Phase skips: every graph of the table is hashed, whichever phase `phases.*` skips." The rule's references to the `## Run mode` heading and block stay.
  - `host/phases.py` → `table_graph_files`: "whichever the run mode skips" becomes "whichever phase `phases.*` skips".
  - `host/setup_functions.py`: delete the **Deliberately not covered** bullet "Step 4's run-mode parse."
  - `host/setup_run.py`: "The run mode, the ledger and pins: the engine's, after setup." becomes "The ledger and pins: the engine's, after setup."
- [ ] **Sweep.** `git grep -n -i -E 'run[ -]mode|run_mode|--skipped' -- devscene-flow-host/README.md devscene-flow-host/src`. Every remaining hit is GraphScene's execution mode ("GraphScene's run mode", "a run-mode drive", "run mode records") or the kept `## Run mode` heading and its readers (`RUN_MODE_HEADING`, `records/ledger.py` → `_run_mode_lines`). Fix any other hit in this task's targets.

**Verification:**

- The sweep above prints no hit outside those two kinds.
- `git diff --stat -- devscene-flow-host/src` shows only the four docstring files of this task, and `git diff -- devscene-flow-host/src` changes no line outside a docstring.

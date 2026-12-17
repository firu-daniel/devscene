### Task 20 — Record the run-complete row and the observations put-back in `docs/flow-graph-walker.md`

**Goal:** Record, as decisions of record with their reasons, what this branch decided: the run driver's eleventh row, the watcher's ready test taking `D`, the hand-off after a passing gate round becoming `done`, the run summary's outcome leaving `D` out, and the observations commit's put-back after a ref lock. Do it in the document that already records each earlier Phase D row this way.

**Depends on:** every earlier task, whose behaviour this records:
- Task 2's graph `cli/templates/scripts/flows/task_run_complete.graph.json`, nodes `check`, `write`, `commit` and `tick`;
- Task 3's watcher ready-test list `A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f G Ds Do Dc D` and its new off reason;
- Tasks 5–6's `Observations.put_back`;
- Tasks 7–11's check, park, script call, functions and runner;
- Task 14's `RUN_COMPLETE_PHASE` (flow `task_run_complete`, owning `D`, narrating `[complete-drive] `);
- Task 18's outcome over every entry but `D`.

**Story-wide facts this task acts on.**
- Decided (task prompt):
  - the summary is written by a script, never an agent, and is the same file the engine session writes;
  - the summary and the `D` tick land in one commit;
  - writing or committing the summary is best-effort, so a failure is logged and `D` is still ticked, never parked;
  - only a failed completion check leaves `D` open;
  - a corpus-staleness entry repeated once per plan round and per reviewer is accepted, not de-duplicated.
- Unchanged: with docs on, the drive still hands off at `Dd`, and the engine session runs the rest of Phase D. The engine session's own run-complete step is unchanged. Showing the summary in the watcher's notification, `/devscene:branch-status` and a job's comment is `feat_run_summary_status`'s.
- A decision of record states each decision with its **Reason:** (`.claude/context/conventions.md` → `## Documents of record`), as `### Phase D — the clarification digest row` does.

### Targets

- `docs/flow-graph-walker.md`: the row-list entries, the ready-test entries, a new `### Phase D — the run-complete row` section, and a dated note under `### Phase D — the improvement observations row`.

**Work:**

- [ ] The row list (after the `**Changed 2026-12-14 (\`feat_clarification_digest_driver\`).**` line about ten rows): add a `**Changed 2026-12-16 (\`feat_done_summary_driver\`).**` line. It says the `task` engine has eleven rows, the ten above then `task_run_complete`, owning `D`, narrating `[complete-drive] ` (`host/phases.py` → `PHASE_TABLES`, `RUN_COMPLETE_PHASE`; `### Phase D — the run-complete row`, below).
- [ ] The ready test (after the matching `feat_clarification_digest_driver` paragraph): add a `**Changed 2026-12-16 (\`feat_done_summary_driver\`).**` paragraph in the same form. The ready test also takes `D`; `PLANNING_DRIVER_REVIEW_ENTRIES` is `A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f G Ds Do Dc D`, so a launch is taken while any of the fifteen is `[ ]`; quote the new off reason verbatim.
- [ ] A new section `### Phase D — the run-complete row`, after `### Phase D — the clarification digest row`, opening `**Decision 2026-12-16 (\`feat_done_summary_driver\`).**` and naming the graph, the row and the modules. Then one bullet per decision with its **Reason:**:
  - the check is §1.8's, reading the ledger and the live configuration, and naming each gated entry on a disagreement;
  - a failed check parks at `check` with a question naming the entries and the four remedies, and answering re-runs the check;
  - the summary is written by the main checkout's `run-summary.sh write`, reached as a process because the flow host cannot import `devscene_run_report`;
  - the summary and the tick land in one `run-summary` commit, and a failed write or commit ticks `D` alone and is logged;
  - the section the script prints is narrated into the run log, keeping the engine session's Done-summary output;
  - the summary's outcome leaves `D` out, since both writers write it as part of ticking `D`;
  - a refused summary commit `HEAD` does not hold stays staged and rides the tick commit, which is accepted;
  - repeated corpus-staleness entries are not de-duplicated.
  
  End the section with *"The hand-off after a `pass` is now `done`, or `Dd` while the docs entry is open, and `G` only on the launcher's `in-session`. This supersedes the hand-off at `D` that `### Phase D — the clarification digest row`, above, records."*, then a **Not yet run.** paragraph naming `devscene-flow-host/tests/test_run_complete_drive.py` and `test_run_complete_run.py`.
- [ ] Under `### Phase D — the improvement observations row`, after its decision bullets, add a `**Changed 2026-12-16 (\`feat_done_summary_driver\`).**` paragraph. A refused observations commit, the closing step's or the drive end's, now puts the file back to its bytes at `HEAD` and, after a ref lock, stages them again with one wrapper call with no flip and no push (`host/observations.py` → `Observations.put_back`). **Reason:** the ref lock leaves the refused bytes staged, and the clarification-digest and run-summary commits that follow in the same drive are built from that index.

**Verification:**

- `grep -n "feat_done_summary_driver" docs/flow-graph-walker.md` prints the four new dated lines.
- `grep -n "### Phase D — the run-complete row" docs/flow-graph-walker.md` prints exactly one line.
- Every code anchor the new text cites resolves: each named module and symbol exists under `devscene-flow-host/src/devscene_flow_host/`, checked with `grep -rn`.

**Deviations from plan:**
- The outcome bullet cites `devscene-run-report/src/devscene_run_report/records/task_run_phases.py` → `LedgerOutcome`, outside `devscene-flow-host/`; it was checked with the same `grep -rn` (`class LedgerOutcome` at `task_run_phases.py:133`).
- The inserts at the row list and the ready test shift lines that point-in-time research files cite by line number (`docs/run-phases-graph-research/04-orchestrator-judgement.md` and its review → `docs/flow-graph-walker.md:244`, `:367`; earlier runs' `harness-runs/` artifacts → `:636`). The plan fixes the placement, and earlier branches' inserts had already moved those anchors; they are navigation hints in point-in-time files, so none was rewritten.

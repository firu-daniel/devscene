### Task 15 — Record the Phase A row in `docs/flow-graph-walker.md` and `docs/watcher.md`

**Goal:** The decision record of the two drivers states what this branch decided for Phase A and fixes the two statements `feat_entry_loops_budget_stop` left wrong; the watcher's operator document says when a launch now takes the driver and what the driver walks.

**Depends on:** Tasks 1–12, whose behaviour this task records and does not change:
- the shipped graph `task_implementation.graph.json` — the canonical block, `review=False`, `already_passing` escalating, plus `close` (`flip_row_entry`) and `close_push` after `pick`'s `done` (Tasks 1, 8);
- the `A` flip as its own node, not a rider on the last unit's commit, so a resume that finds the index all `[x]` with `A` `[ ]` flips it; `LoopDone` only when the index is all `[x]` and `A` is resolved (Task 7);
- the answered escalation of a unit delivered verbatim, between the untrusted-data markers, on a trailing `context_notes:` of that unit's next implementer dispatch, its index reported on the `consumed:` line so the watcher archives it; the only thing `context_notes:` carries on this path; the driver writes no `dispatch_additions/<branch>.md` block for it — the archived pair and the run's clarification digest are its record (Task 9);
- the two routes the research proposed and the task prompt set aside — standing rulings appended to the story index's `## Context`, and implementers reading ticked siblings' `**Deviations from plan:**` — are not built;
- `layer-implementer` applies ask-vs-assume and records `**Assumption:**` lines, which `branch-reviewer` and `skeptic-reviewer` judge (Tasks 3, 4, 6);
- `run_engine`'s per-row resolved check and `_run_loop_row` (Task 10); the row's core-agreement checks (Task 11); `PHASE_TABLES["task"] == (PLANNING_PHASE, IMPLEMENTATION_PHASE)` (Task 12);
- the watcher taking the driver when planning **or** Phase A is pending (Task 2).

### Targets

- `docs/flow-graph-walker.md` → `## 5. The two drivers`
- `docs/watcher.md` → `### Script-driven planning (opt-in pilot)`

**Work:**

- [ ] `flow-graph-walker.md`: after the driver-choice **Decision.** that reads *"whose planning is not finished — the run's ledger is absent or its first phase is pending"*, add a dated **Changed 2026-12-07 (`feat_phase_a_implementation`).** paragraph — in the shape the document's other **Changed** paragraphs take, leaving the decision as recorded — saying the driver now also runs when Phase A is pending, and walks Phase A before handing off.
- [ ] `flow-graph-walker.md`: a Phase A decision block in the section's existing **Decision.** / **Reason.** form, covering the bullets under **Depends on** above that are decisions — the row and its graph, the `A` flip node and why it is a node, the answer delivery and its record, the two routes not built, ask-vs-assume in the implementer — each citing the code of record by path and symbol.
- [ ] `flow-graph-walker.md`: in the resume-rule bullet, *"A resumed commit passes `--require-work` unless …"* becomes *"Every commit passes `--require-work` unless …"*; and **Not yet run.** no longer says *"No shipped graph walks a loop on this branch"* — it says the `task_implementation` graph now walks one, and that the same three real-run checks are still owed and none has been run (a job stopping with `stopped: budget` before a unit that does not fit and its chained job resuming at that unit; a local run never stopped by the time check; a unit killed between two layer implementers re-running whole on the next drive, with no leftover files). Record no figure or result: none was measured.
- [ ] `watcher.md`: **When a launch takes it.** reads *"either the run's ledger is absent or its planning phase or Phase A is pending"*, and the `planning driver off` reason it quotes, if any, matches Task 2's `the ledger's planning and Phase A are both done, so neither is pending`; **The sequence** names the table's two rows — `task_plan_writing` owning `P1`–`P3`, then `task_implementation` owning `A` — instead of *"today one row"*, and says the engine session then starts at the next open ledger entry.

**Verification:**

- `git grep -n "No shipped graph walks a loop\|A resumed commit passes\|today one row" -- docs/flow-graph-walker.md docs/watcher.md` prints nothing.
- Every path and symbol the new text cites resolves with `git grep -n` in this checkout.

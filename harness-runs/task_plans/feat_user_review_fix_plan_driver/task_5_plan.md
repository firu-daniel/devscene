### Task 5 — Decide where a fix-planning walk enters

**Goal:** From the ledger, the parks, the saved walk and the committed files, decide whether a drive of fix planning is done, still parked, continues its walk, or starts at the writer or at the review round, with the right count of failed rounds.

**Depends on:**

- Task 2's graph: flow `user_review_fix_planning`, entries `fix_plan_writer` and `fix_plan_round`, paths `fix_plan_index`, `fix_plan_files`, `revision_note` and `answers_record`, counter `iteration` with cap 5, and the placeholders `{review_round}` and `{round_suffix}`.
- Task 3: `round_suffix(number)`; `parse_applied_answers(text, source=…) -> AppliedAnswers(start_round, indices)`; `read_fix_plan_pairs` and `read_open_fix_plan_parks`, both `(repo_root, state_dir, branch, index)`; `FIX_PLANNING_ENTRIES`.

**Where this task stops.** It decides and runs nothing. Running the decision is Task 8's; the prompt an answered start sends is Task 6's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_graph.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_entry.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/resume.py`
- `devscene-flow-host/tests/test_fix_plan_graph.py` (new), `tests/test_fix_plan_entry.py` (new), `tests/test_resume.py`

**Work:**

- [ ] `fix_plan_graph.py`: own `FIX_PLANNING_FLOW` and the node, path and binding names as `Final`s. `bind_review_round(graph, number) -> FlowGraph` returns the graph with `{review_round}` and `{round_suffix}` filled in every path and findings folder, built with `dataclasses.replace`, so every existing reader of a graph's paths works unchanged. The graph-change digest is read from the file, so binding never changes it.
- [ ] `resume.py` → `rebuild_resume`: add `budget_start: int | None = None`. When given, it is the round the limit counts from, in place of the one derived from missing notes, and a spent limit is not restarted at the writer: the round closes `FAIL` from its files, the walk takes its cap again, and the cap park is written again. Without it the function behaves as today.
- [ ] `fix_plan_entry.py`: `decide_fix_plan_entry(walker, repo_root, state_dir, branch)`, over the bound graph, reusing `planning_entry.py`'s `ContinueWalk`, `StartWalk`, `StillParked` and `PlanningDone`. First match wins:
  1. `R1` and `R2` resolved: a saved call, or an answered park at a function node, continues; an open park at one is still parked; anything else is done.
  2. An open park of this fix plan is still parked, naming its node.
  3. A saved call, or a park at a function node resuming at itself, continues and re-runs that call alone, whether or not the answer is still on disk. The two question nodes, `commit_question_lessons` and `push_question_lessons`, are the exception: the questions lived only in the drive that asked them, so these read on.
  4. The writer's pairs are this fix plan's answered pairs raised by `fix_plan_writer`, `fix_plan_round` or a gate, never by a function node, whose number the committed answers record does not list. With any, start at `fix_plan_writer` with those pairs and `round_resume`'s next round number, the counter at 0.
  5. A saved dispatch or set continues when its inputs exist: the plan in `HEAD` for a gate or a revision, and every findings file a revision carries.
  6. Otherwise start: at `fix_plan_round` through `rebuild_resume` with `budget_start` from the committed answers record when the plan index is in `HEAD`, else at `fix_plan_writer`. A plan on disk that is not in `HEAD` is unfinished work, never a plan. A walk the store cannot read is no walk, its reason passed on as `lost_walk`.
- [ ] `fix_plan_entry.py` → `interrupted_paths(walker, state_dir, branch)`: the repo-relative files and folders an interrupted drive may have left uncommitted — the plan's index and folder, both findings folders, `<state_dir>/plan_revisions/<branch>/` and `<state_dir>/lessons.md` — or `()` when there is no saved walk, or it is finished or waits on `<questions_ask>`. In those cases everything was committed, so a change is a person's. Task 10 passes the result to the working-tree check.
- [ ] State in the docstring that the drive never discards this walk for a restore: a restore touches nothing under `stateDir`, and no step here reads anything else back.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_plan_entry.py`, `… tests/test_fix_plan_graph.py` and `… tests/test_resume.py` pass, the existing `test_resume.py` cases unedited.
- One case per numbered rule and per exception in it.
- With no saved walk and rounds 0 to 3 committed as failed, each with its revision note, the round starts with counter 3 or 4 as the files say, never 0. With an answer applied at round 3, it counts from 3. With five failed rounds and no answer, the start leads to the cap.
- Round 2 of a user review reads none of round 1's files, pairs or records.

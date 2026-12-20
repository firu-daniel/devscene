### Task 5 — Decide where a fix-planning walk enters

**Goal:** From the ledger, the parks, the saved walk and the committed files, decide whether a drive of fix planning is done, still parked, continues its walk, or starts at the writer, at the review round or at the fix plan's own commit, with the right count of failed rounds.

**Depends on:**

- Task 2's graph: flow `user_review_fix_planning`, entries `fix_plan_writer`, `fix_plan_round` and `commit_fix_plan` (the function node that commits the converged plan and ticks `R2`), paths `fix_plan_index`, `fix_plan_files`, `revision_note` and `answers_record`, counter `iteration` with cap 5, and the placeholders `{review_round}` and `{round_suffix}`.
- Task 3: `round_suffix(number)`; `parse_applied_answers(text, source=…) -> AppliedAnswers(start_round, indices)`; `read_fix_plan_pairs` and `read_open_fix_plan_parks`, both `(repo_root, state_dir, branch, index)`; `FIX_PLANNING_ENTRIES`.

**Where this task stops.** It decides and runs nothing. Running the decision is Task 8's; the prompt an answered start sends is Task 6's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_graph.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_entry.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/resume.py`
- `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py`
- `devscene-flow-host/tests/test_fix_plan_graph.py` (new), `tests/test_fix_plan_entry.py` (new), `tests/test_resume.py`, `tests/test_branch_artifacts.py`

**Work:**

- [ ] `branch_artifacts.py`: add `LESSONS_PATH: Final = "{state_dir}/lessons.md"` and `PLAN_REVISIONS_FOLDER: Final = "{state_dir}/plan_revisions/{branch}/"`. `fix_plan_entry.py` imports both, and so does Task 6's module; neither name is spelled anywhere else in `host`. In the module docstring, name `LESSONS_PATH` among the names every branch shares, which carry no `{branch}`, and say that both values are the paths `plugin/agents/user-review-fix-plan-writer.md` names.
- [ ] `fix_plan_graph.py`: own `FIX_PLANNING_FLOW` and the node, path and binding names as `Final`s. `bind_review_round(graph, number) -> FlowGraph` returns the graph with `{review_round}` and `{round_suffix}` filled in every path and findings folder, built with `dataclasses.replace`, so every existing reader of a graph's paths works unchanged. The graph-change digest is read from the file, so binding never changes it.
- [ ] `resume.py` → `rebuild_resume`: add `budget_start: int | None = None`. When given, it is the round the limit counts from, in place of the one derived from missing notes, and a spent limit is not restarted at the writer: the round closes `FAIL` from its files, the walk takes its cap again, and the cap park is written again. Without it the function behaves as today.
- [ ] `fix_plan_entry.py`: `decide_fix_plan_entry(walker, repo_root, state_dir, branch)`, over the bound graph, reusing `planning_entry.py`'s `ContinueWalk`, `StartWalk`, `StillParked` and `PlanningDone`. Its docstring states that the drive never discards this walk for a restore: a restore touches nothing under `stateDir`, and no step here reads anything else back. First match wins:
  1. `R1` and `R2` resolved: a saved call, or an answered park at a function node, continues; an open park at one is still parked; anything else is done.
  2. An open park of this fix plan is still parked, naming its node.
  3. A saved call, or a park at a function node resuming at itself, continues and re-runs that call alone, whether or not the answer is still on disk. The two question nodes, `commit_question_lessons` and `push_question_lessons`, are the exception: the questions lived only in the drive that asked them, so these read on.
  4. `R1` resolved and `R2` open, with nothing to continue under rule 3: start at `commit_fix_plan`, with no resume and no pairs. The passing round is already committed, so no writer and no reviewer runs again.
  5. The writer's pairs are this fix plan's answered pairs raised by `fix_plan_writer`, `fix_plan_round` or a gate, never by a function node, whose number the committed answers record does not list. With any, start at `fix_plan_writer` with those pairs and `round_resume`'s next round number, the counter at 0.
  6. A saved dispatch or set continues when its inputs exist: the plan in `HEAD` for a gate or a revision, and every findings file a revision carries.
  7. Otherwise start: at `fix_plan_round` through `rebuild_resume` with `budget_start` from the committed answers record when the plan index is in `HEAD`, else at `fix_plan_writer`. A plan on disk that is not in `HEAD` is unfinished work, never a plan.

  In every rule, a walk the store cannot read is no walk, and whichever start follows passes its reason on as `lost_walk`.
- [ ] `fix_plan_entry.py` → `interrupted_paths(walker, state_dir, branch)`: the repo-relative files and folders an interrupted drive may have left uncommitted — the plan's index and folder, both findings folders, `PLAN_REVISIONS_FOLDER` and `LESSONS_PATH`. It returns them also when there is no saved walk or the store cannot read it: a killed drive whose walk was lost leaves the same files modified, and the launch must go on from its commits. For a readable walk, decide by its saved step, never by whether the walk is finished: GraphScene saves a `Stop` as a finished walk too.

  | Saved step | Result | Why |
  |---|---|---|
  | `End`; an `Interrupt` on `<questions_ask>` | `()` | everything was committed, so a change is a person's |
  | `Stop`, reason `cap` or `branch_gone` | `()` | the plan is committed. At the limit the question names the plan, so a person may edit it before answering, and the check must report that edit before a writer run could return it to `HEAD` |
  | `Stop`, reason `error` or `blocker` | every path | a writer that failed leaves its unfinished files, and the answer must still reach the next writer |
  | any other step, an `Interrupt` on `<ask>` at a function node included | every path | a drive stopped in the middle, or a refused commit |

  Task 10 calls it only while `R1` or `R2` is open, and passes the result to the working-tree check.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_plan_entry.py`, `… tests/test_fix_plan_graph.py`, `… tests/test_resume.py` and `… tests/test_branch_artifacts.py` pass, the existing `test_resume.py` cases unedited. `test_branch_artifacts.py` asserts both new values as literals.
- One case per numbered rule and per exception in it. For rule 4: `R1` ticked and `R2` open starts at `commit_fix_plan` with no resume and no pairs, with the walk missing and with it unreadable, the second carrying `lost_walk`; with a saved call it continues that call.
- `interrupted_paths` gives every path above for a saved writer or review step, for a walk waiting on `<ask>` at a function node, for a `Stop` with reason `error` and one with reason `blocker`, for a missing walk and for an unreadable one. It gives `()` for an `End`, for a walk waiting on `<questions_ask>`, for a `Stop` with reason `cap` and for one with reason `branch_gone`. One case each.
- With no saved walk and rounds 0 to 3 committed as failed, each with its revision note, the round starts with counter 3 or 4 as the files say, never 0. With an answer applied at round 3, it counts from 3. With five failed rounds and no answer, the start leads to the cap.
- Round 2 of a user review reads none of round 1's files, pairs or records.

**Deviations from plan:**

- With `budget_start`, `rebuild_resume` counts the next revision note only when `HEAD` holds it. The plan does not say this. Without it, a writer killed during a revision, its walk lost, leaves a note that opens the next round over a half-revised plan.
- With `budget_start`, a resume numbered below it opens `budget_start`'s whole set with the counter at 0. The plan does not name this case: a gate that stopped round 2 with one review file missing, then an answer applied at round 3, gives the number 2 and a counter of -1, which GraphScene refuses.
- **Assumption:** under rule 1, a saved park at a function node whose question is not open continues, whether or not its answer is on disk, as rule 3 does. Calling it done would contradict `engine_run.py` → `_function_row_resolved`, which keeps such a row open, and end in its "picked twice" fault. Reversible: one line of `decide_fix_plan_entry`.
- **Assumption:** under rule 1, an open park at a function node is read before an answered one at the same node, so an earlier failure's answer never re-runs a later failure. Reversible: the order of two checks.
- Not solved here, for Task 8 and Task 12: a start at the round, after a lost walk, leaves a half-revised plan and its note on disk, and `commit_round_fail` stages the plan, its folder and the revisions folder. The half-revised plan then lands in `HEAD`, so `FixPlanExecutor`'s return to `HEAD` no longer removes it. The drive must return those paths to `HEAD` before such a start; this task decides and runs nothing.

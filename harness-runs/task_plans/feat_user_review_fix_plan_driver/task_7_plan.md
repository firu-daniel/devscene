### Task 7 — Act on a stopped fix-planning walk: parks, pauses and the hand-off

**Goal:** Turn each way a fix-planning walk can stop into what a person or the next launch needs: a question that can be answered on its own, a pause that loses nothing, or a summary and the hand-off.

**Depends on:**

- Task 3's `FIX_PLAN_PARK_PREFIX`, `"Fix plan: "`: a park belongs to a fix plan only when its body holds `Fix plan: <index path>` on a line of its own.
- Task 4's `commit_review_round(wrapper, repo_root, review_round, iteration, *, partial, flip=None, push)` and `FixPlanFunctions.run(call)`, whose functions are safe to run again.
- Task 5's node and path names, and the round-bound graph.

**Where this task stops.** It acts on a finished drive's outcome, which Task 8 builds: `FixPlanOutcome(kind, exit, sessions, pending, time_stop, writer_counts)`, defined here as a frozen dataclass. `kind` is `done`, `kill_switch`, `stop_file`, `parked` or `run`; `pending` is the walk's saved step.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_exits.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_templates/` — one `.md` file per park body: `questions.md`, `limit.md`, `not_done.md`, `refused.md` (new)
- `devscene-flow-host/tests/test_fix_plan_exits.py` (new)

**Work:**

- [ ] Parks. Write each once through `row_walk.py` → `park_once`, raised by `<flow> <node>`, its body carrying the `Fix plan:` line and ending in `## Q<k>` sections. Reuse `run_exits.py`'s literals for narration and question headings, and prefix the body `call_failures.function_failure_park` gives for a function node.
  - **The writer's questions** (`<questions_ask>`, taken at `push_question_lessons`): raised by `fix_plan_writer`, never by the push node, because an origin that names a function node means a failed call and its answer never reaches the writer. One section per item of the return, its first line the heading and the rest the body, word for word.
  - **The limit** (`<escalate>`, reason `cap`): first make the last round's commit with `commit_review_round(partial=False, push=True)`, since the limit is taken before that node runs. The question says that five review rounds failed, names each review that failed the last round with its file, names the plan, and lists the open entries of its `## Rejected findings` when it has any.
  - **An agent that cannot do its work** (`<escalate>`, reason `blocker` or `error`): first save the round's review files with `commit_review_round(partial=True, push=True)` when a gate was out. One part per agent, with its `blocker` text, or its failure reason and its attempts.
  - **A call that failed, and a refused step.**
- [ ] When the latest complete review round failed and the plan has not been revised since, the question and not-done parks also name that round's failed review files. An answered writer gets only the question and the answer, so this is how it learns which findings are still open.
- [ ] Halts. Before a `stop`, `pause` or `undelivered` halt is recorded: a pending commit or push call is run through `FixPlanFunctions`, and after `commit_lessons` so is `commit_fix_plan_draft`, then one push; a pending review set gets `commit_review_round(partial=True, push=True)`; a pending writer gets nothing, because what it left is unfinished. A refused save is narrated and observed as `silent-failure`, and the halt goes on. Then act as the planning row does: `write_pause` for a pause, a time stop and an overload, under the phases `fix planning`, `fix planning (job time limit)` and `fix planning (API overload)`, and `run_exits.act_on_exit` for STOP and the kill switch with the user-review engine's re-entry command.
- [ ] The hand-off. On an `End`, narrate that the fix plan converged, its index and folder, the four counts of the writer's last return or `not reported in this session`, each skipped gate, and `run_exits.DISPATCH_ADDITIONS_LINE`. `done` narrates nothing. Both are `handed_off`.
- [ ] List every return field this module reads in one `Final`, as `run_exits.py` → `RETURN_FIELD_READS` does, and test each against its agent's schema under `plugin/schemas/`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_plan_exits.py` passes.
- Every park's whole text is asserted as a literal, for the limit with one and with both reviews failed, with and without rejected findings.
- Each halt kind is asserted over each pending step: the wrapper calls made, the pause files and the returned stop kind. A refused save still pauses.
- A second call over a standing park writes no second question.

**Deviations from plan:**

- The plan names no text for a `Stop` with reason `branch_gone`, which the graph takes at every push node. It parks with `refused.md`, raised by the push node, quoting the push line.
- After a pending `commit_question_lessons` only the push follows, with no `commit_fix_plan_draft`. The plan says "after `commit_lessons`", which is also that node's function, but its writer asked questions and wrote no plan. The calls that follow are read from the graph's `committed` edges.
- A refused save before a park is handled as one before a halt: narrated, observed as `silent-failure`, and the question is still written. The plan says this only for halts.
- A `Stop` at a held gate carries no round number, so the partial commit's number comes from the review files and the revision note on disk.
- **Assumption:** a `Refused` park is raised by `fix_plan_round`, as the planning row raises its own by `plan_round`, because a `Refused` names no node. Reversible: one argument in `fix_plan_exits.py` → `_refused`.
- **Assumption:** `FixPlanOutcome.writer_counts` is the writer's whole last `returned` document, and a count missing from it reads `not reported in this session`. Reversible: Task 8, which fills it, is not written yet.

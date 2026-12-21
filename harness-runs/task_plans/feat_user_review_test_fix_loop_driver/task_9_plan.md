### Task 9 — Make and review a round's test fixes in its Run gates drive

**Goal:** Wire the reviewed fix loop into `run_review_gates_row`. On G.0's `fix` arm the driver then makes each test fix of the round, has each layer reviewed, commits and pushes it with its review files, and runs the next gate round. It parks with the round's line when a fix cannot be made or a layer's review limit is spent, and hands an answer to that fix's next attempt.

**Depends on:**

- Task 2: `FixItemAnswers(graph, row, *, repo_root, state_dir, branch, names=…, round_line=…, nodes=…)`, with `notes_for`, `unit_committed`, `answered_after(unit, layer) -> int` and `consumed(pending_nodes) -> tuple[int, ...]`.
- Task 3: `REVIEWED_FIX_LOOP_NODES`, `review_gate_fix_row(number, j)` and `names_review_gate_fix(number)`. Also `GateFixLoop(…, gate_key=, row=, answers=, reviews=, on_picked=, on_committed=)` with `.prompt`, `.executor(inner, documents)`, `.functions(j)` and `.last_failed`, and `GateFixBoundary(inner, *, repo_root, state_dir, branch, gate_key=, row=)`.
- Task 5: `act_on_review_gates_exit(…, failed_review: FailedReview | None = None)`.
- Task 6: `host/review_gate_fixes.py` → `start_round_fixes(*, parked_node, fix_unfinished, worktree, main_repo, state_dir, branch, environ, narrate, observations) -> bool`, and `host/loop_run.py` → `pending_nodes(walker)` and `RERUN_WHOLE_NODES`.
- Task 8: the shipped graph's `pick`, `limit`, `implement`, `review`, `advance`, `commit` and `fix_push`, calling `pick_entry`, `check_review_limit`, `advance_layer` and `commit_entry`.

**Where this layer stops.** A task run's Run gates keep their behaviour: `run_gates_row` passes none of the new arguments, so its fixes stay unreviewed and its parks and commits are unchanged. Handing this row `fix_unfinished` from the engine is Task 10's; until then the engine passes nothing and the default `False` applies. The canonical-loop and document agreement is Task 11's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates.py`
- `devscene-flow-host/src/devscene_flow_host/host/gates_dispatch.py`
- `devscene-flow-host/src/devscene_flow_host/host/review_gates_run.py`
- `devscene-flow-host/tests/test_run_gates.py`, `tests/test_gates_dispatch.py`, `tests/test_review_gates_run.py`

**Work:**

- [ ] `run_gates.py`:
  - `CHECK_REVIEW_LIMIT` (`host/entry_loop.py`) joins `RUN_GATES_FUNCTIONS`, valued `LOOP_FUNCTIONS[CHECK_REVIEW_LIMIT]`, and `_FIX_LOOP_FUNCTIONS`. On an arm other than `fix` it is `Failed("agent", NO_OPEN_FINDING_ERROR…)`, as `advance_layer` is.
  - Remove the `fix_line` parameter and `SESSION_FIX_LINE`. `resolve_gate_round` narrates `FIX_LINE` on the `fix` arm for every gate key.
  - Update the docstring: a round passes `review_gate_key(<n>)`, `USER_REVIEW_RUN_GATES_ENTRY` and a `fix_loop`.
- [ ] `gates_dispatch.py`: `REVIEW_NODE` is the fix loop's as `IMPLEMENT_NODE` is. The builder returns `fix_prompt(dispatch)` for either. The executor delegates either to its `fix` executor, and refuses either when no `fix` executor was given, with the existing wording over the node's name. The prompt-source check at construction skips both. Update the docstring.
- [ ] `review_gates_run.py`, the drive. `run_review_gates_row(request, *, worked_in_this_drive, fix_unfinished: bool = False, read_process_table=…)`:
  - **The saved walk.** A saved `Call` at a node of `REVIEWED_FIX_LOOP_NODES` is not continued: the walk starts from `resolve`. `parked_node` is the node of the answered function interrupt being continued, or of a saved `Stop` at a node of `REVIEWED_FIX_LOOP_NODES`, which the open-park check has already shown answered; otherwise it is `None`.
  - **The drive start.** When the drive-start round's arm is `fix`, or the saved step's node is in `REVIEWED_FIX_LOOP_NODES`, or `fix_unfinished` holds, `start_round_fixes` runs before the walk. `True` makes the walk start from `resolve`. Any other drive neither publishes nor restores.
  - **The answers.** `FixItemAnswers` over `review_gate_fix_row(number, k)`, with `names=names_review_gate_fix(number)`, `round_line` the round's line and `nodes=REVIEWED_FIX_LOOP_NODES`. `k` is the highest-numbered existing test fix plan index of the round's gate key, or the drive-start round when there is none.
  - **The loop.** One `GateFixLoop` with `gate_key`, `row=lambda j: review_gate_fix_row(number, j)`, those answers, and `reviews` building `LayerReviews(row, repo_root=…, state_dir=…, branch=…, cap=graph.counters[ITERATION_COUNTER].cap, answered_after=answers.answered_after)`. Its `on_picked` writes the label to `OpenFixStore`, and its `on_committed` clears the store, each under `RefusalStore`'s lock, as `host/loop_run.py` does.
  - **The run.** The boundary is `GateFixBoundary(EverySet(…), …, gate_key=gate_key, row=…)`. `RunGatesFunctions` takes `fix_loop=` and no `fix_line`. The builder takes `fix_prompt=fix_loop.prompt`, and `GatesExecutor` takes `fix=fix_loop.executor(claude, sessions.return_document)`.
  - **Acting on the exit.** The exit is given `failed_review=fix_loop.last_failed`.
  - **`consumed`.** The existing `unread`, less every pair whose origin node is in `REVIEWED_FIX_LOOP_NODES`; then `ReviewAnswers.consumed()`; then `answers.consumed(pending)`, where `pending` is `pending_nodes(walker)` after a `Halt` and `()` otherwise. Ascending and without duplicates.
  - Update the docstring's rule and remove "The fix loop" from *"Deliberately not covered"*.
- [ ] Tests:
  - `test_run_gates.py`: `check_review_limit` through a given fix loop on the `fix` arm, its refusal on another arm, and `FIX_LINE` narrated for a `review_2` key.
  - `test_gates_dispatch.py`: a `review` dispatch gets the fix prompt and the fix executor, and with no fix executor it is refused naming `review`.
  - `test_review_gates_run.py`: the existing case that expects a hand-off at `RG` on the `fix` arm now expects the fix made, reviewed and committed. New cases:
    - a fix's implementer prompt carries this round's answered blocker for that fix and not an earlier round's;
    - an answered review-limit park at `limit` restores and starts again from `resolve`;
    - an answered commit park continues at `commit`;
    - `consumed` keeps an answered fix park until that fix's commit lands;
    - a task-run pair is never read.
  - **Deviations from plan:** `tests/test_review_gates_run.py` held no case expecting a hand-off at `RG` on the `fix` arm, so none was changed. `test_the_fix_arm_makes_reviews_and_commits_the_fix_then_runs_the_next_round` is new and covers that arm. The cases that do expect `next: RG` on the `fix` arm are in `tests/test_user_review_run_gates_interruptions.py` (`test_an_unreadable_walk_restarts_at_resolve_and_writes_no_committed_plan_again`, and the `_NEXT_RG` answers after a plan commit) and the drive suite `tests/test_user_review_run_gates_drive.py`. Tasks 12 and 13 own those files, so this task neither edited nor ran them, and they may fail until those tasks land.
  - **Deviations from plan:** `docs/flow-graph-walker.md` still says the round's `RunGatesFunctions` take `SESSION_FIX_LINE` and no fix loop. That file is outside this layer's path (`devscene-flow-host`) and was left as it is.
  - **Assumption:** `k`, the round whose index `FixItemAnswers` reads, is taken after `start_round_fixes` runs. That restore leaves the committed test fix plan indices alone, so moving the read before it changes nothing, and moving it is reversible.
  - **Assumption:** the stub commit wrapper in `tests/test_review_gates_run.py` stages every change outside the state directory plus the plan and the `--findings` folder. It stands in for `unit-commit-lib.sh`'s stage set, which the `cli` suite owns, and can be swapped for Task 12's shared drive run.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_gates_run.py` passes, and so do `tests/test_run_gates.py` and `tests/test_gates_dispatch.py`, run the same way.
- `git grep -nw "SESSION_FIX_LINE" -- devscene-flow-host` finds nothing, and `git grep -nw "fix_line" -- devscene-flow-host/src devscene-flow-host/tests/test_run_gates.py` finds nothing. Other `fix_line` names in the package's tests (`tests/test_engine_run.py`'s review-row field, `tests/test_item_reviews.py`'s test name) are not this task's and stay as they are.

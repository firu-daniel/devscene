### Task 3 — Key the Run gates fix loop by gate key and give a round its reviewed row

**Goal:** Make `host/fix_loop.py` run a user-review round's test fixes as well as a task run's. Give a round a reviewed row whose fixes are named with their gate round and their user-review round. Key the loop, its boundary and its open units by gate key and row, so one round's fixes, reviews and answers are never another round's or the task run's.

**Depends on:**

- Task 1: `records/test_fix_plans.py` → `test_fix_findings_root(state_dir, branch, gate_key, j) -> str`, `<state_dir>/test_fix_point_reviews/<branch>_<gate_key>_round_<j>/`.
- Task 2: `FixItemAnswers` with `names`, `round_line` and `nodes`. Only its `notes_for(label) -> str` and `unit_committed(label) -> None` are called here.

**Where this layer stops.** Every new parameter defaults to the task run's value, so `host/run_gates_run.py` → `run_gates_row` needs no change and a task run's fixes stay unreviewed. Composing these pieces for a round — the answers, the `LayerReviews` factory, the open-fix record — is Task 9's. Routing the `limit` and `review` nodes to this loop is Task 9's too, in `host/run_gates.py` and `host/gates_dispatch.py`. `FIX_LOOP_NODES` keeps its five members, because `tests/test_run_gates_agreement.py` holds the task graph's loop to exactly that set.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_loop.py`
- `devscene-flow-host/tests/test_fix_loop.py`

**Work:**

- [ ] The round's row and names:
  - `REVIEWED_FIX_LOOP_NODES: Final = FIX_LOOP_NODES | {LIMIT_NODE, REVIEW_NODE}`, taking `LIMIT_NODE` and `REVIEW_NODE` from `host/entry_loop.py`.
  - `review_gate_fix_row(number: int, j: int) -> LoopRow`, with `gate_key = review_gate_key(number)`. Its fields are those of `gate_fix_row(j)` over `gate_key` (`row="G"`, `index` `test_fix_plan_path`, `detail_file` `test_fix_findings_dir(…) + "finding_{k}.md"`, `word="Finding"`, `heading_in_index=True`, `commit_unit="review_item"`, `review_first_line="Review the in-progress review item."`, `unit_label="Item {n}"`), each over the `"{state_dir}"` / `"{branch}"` templates. Two fields differ: `findings_folder=test_fix_findings_root(…, gate_key, j) + "item_{n}/"`, keyed by the walk position as row `G.4` keys it, and `park_label=f"Finding {{k}} of gate round {j} of user-review round {number}"`.
  - `names_review_gate_fix(number: int) -> Callable[[str], bool]`, true exactly for a `park_label` text of that round, any gate round and any `{k}` of `[A-Za-z0-9.]+`, by `fullmatch`. It is false for `Finding 1 of gate round 1`, the task run's label, for `Finding 1 of user-review round 2`, the round's fixes' label, and for another user-review round's label.
- [ ] `GateFixLoop` keyword parameters, each defaulting to today's behaviour:
  - `gate_key: str = TASK_GATE_KEY`, used by `_open_round`.
  - `row: Callable[[int], LoopRow] = gate_fix_row`, used wherever `gate_fix_row(j)` is called now.
  - `answers` typed as a `Protocol` with `notes_for` and `unit_committed`, which `UnitAnswers` and `FixItemAnswers` both satisfy.
  - `reviews: Callable[[LoopRow], LayerReviews] | None = None`. Given, round `j`'s `LayerReviews` is built once from `row(j)` and cached by `j`. It is passed as `review_limit=reviews.spent` to `EntryLoopFunctions` and as `reviews=` to `LoopPromptBuilder` and `EntryLoopExecutor`.
  - `on_picked: Callable[[str], None] | None = None`, passed to `EntryLoopFunctions`.
  - `on_committed: Callable[[str], None] | None = None`, called after `answers.unit_committed` inside the `on_committed` handed to `EntryLoopFunctions`.
- [ ] `GateFixLoop.last_failed -> FailedReview | None`: the `last_failed` of the `LayerReviews` of the round last used by `functions`, `prompt` or the executor, `None` without `reviews`. It is the review-limit park's `failed_review` (Task 5).
- [ ] `GateFixBoundary(inner, *, repo_root, state_dir, branch, gate_key: str = TASK_GATE_KEY, row: Callable[[int], LoopRow] = gate_fix_row)`. It tests the pending set against `REVIEWED_FIX_LOOP_NODES`, resolves the round under `gate_key` and builds `UnitBoundary` over `row(j)`. `open_fix_units(repo_root, state_dir, branch, gate_round, *, row: Callable[[int], LoopRow] = gate_fix_row)` uses `row`. Update the module docstring for each rule above.
- [ ] `test_fix_loop.py`: cases for `review_gate_fix_row(2, 3)`'s rendered index, detail file, findings folder (`harness-runs/test_fix_point_reviews/feat_x_review_2_round_3/item_1/` for `n="1"`) and park label. Cases for `names_review_gate_fix`'s accepted and refused labels as listed above. A `GateFixLoop` keyed by `review_2` with a `reviews` factory: its `pick_entry` raises a planted review-limit park only after the factory's count, and its prompt for an iteration-0 dispatch over a failed review names the earlier review. A `GateFixBoundary` keyed by `review_2` answers `None` for a pending `limit` call and for a pending `review` dispatch. Every existing task-run case passes unchanged.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_loop.py` passes.
- `grep -n "FIX_LOOP_NODES" devscene-flow-host/src/devscene_flow_host/host/fix_loop.py` shows `FIX_LOOP_NODES` still built from the same five node names.

**Deviations from plan:** The plan's case "its `pick_entry` raises a planted review-limit park only after the factory's count" is tested at the function that answers the review limit, `check_review_limit` at the `limit` node: `pick_entry` never consults `review_limit` (`host/entry_loop.py` → `EntryLoopFunctions._pick`). The case plants failed reviews under the round's findings folder with `cap=2`. It asserts `within` and `last_failed is None` after one review, then `spent` with `LayerReviews.spent`'s detail and the matching `last_failed` after two.
- **Assumption:** `GateFixLoop.last_failed` follows the round `functions(j)` was last called with, or the round `_open_round` last resolved for `prompt` or the executor. Changing the rule touches only that property and its two setters, so it is reversible.

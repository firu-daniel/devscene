### Task 11 — A meta-reviewed row enters at the answer re-dispatch or the `Bm` flip

**Goal:** `host/loop_entry.py` → `decide_loop_entry` decides where a meta-reviewed generator row's drive enters. It enters at `answer` when an answered review question is pending, and at `meta_flip` when `Bg` landed but `Bm` did not. The two park checks stay first. A resumed drive must never regenerate the review over a pending answer: that would lose the user's answer.

**Depends on:**
- Task 6, for `records/review_park.py` → `pending_review_answers(repo_root, state_dir, branch, index_path) -> tuple[ReviewParkPair, ...]`, which reads pending as the core's **A resumed session.** does: a complete pair naming `Review park: <index>` whose answer name is not on the committed index's `Park answer consumed:` line.
- Task 7, for `ANSWER_NODE`, `META_FLIP_NODE`, `ReviewGenerator.meta` (`MetaReview.entry` = the meta-review's ledger entry) and `ReviewGenerator.questions_origin`.

**The order, restated whole** — the module docstring's rule after this task:
1. An open question whose origin, read against `walker.graph` by `call_failures.origin_node`, is a node of the graph is `LoopStillParked` naming it. A park is left only by its answer, and the unanswered review-question park, raised by `<flow> questions_push`, is caught here.
2. `planning_entry.answered_park` is `ContinueLoop`. A review-question park resumes at `answer`, not at its own node, so this never fires for it.
3. For a row with a `generator`, the generating entry's mark:
   - open, or no line: `StartLoop(ANSWER_NODE)` when the generator has `questions_origin` and `pending_review_answers` over the rendered index is non-empty; otherwise `StartLoop(GENERATE_NODE)`;
   - `[-]`: `LoopDone` when every other entry the row owns — `meta.entry` when there is a `meta`, then `row.ledger_entry` — is `[-]` too. Otherwise `RecordError("the ledger '<path>' has <review_entry> [-] but <first such entry> not")`. For today's rows this is today's message unchanged;
   - `[x]`: on a row with a `meta`, `meta.entry` open or with no line is `StartLoop(META_FLIP_NODE)`; anything else reads on.
4. No open entry with the row's entry resolved is `LoopDone`; otherwise `StartLoop(PICK_NODE)`, as today.

`loop_resolved` still holds exactly when this returns `LoopDone`.

**Where this task stops.** Acting on the decision belongs to Task 13: removing a stale index before `generate`, and building the answer prompt from the pairs. This module only decides. It writes nothing and runs no dispatch. Rows with no `meta` and no `questions_origin` decide exactly as today.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_entry.py`
- `devscene-flow-host/tests/test_loop_entry.py`

**Work:**

- [ ] `decide_loop_entry`: implement rule 3's three arms above, keeping rules 1, 2 and 4 and their order. Keep the existing `[-]` message's wording for a row with no `meta`.
- [ ] Restate the module docstring's rule in the order above, and add `pending_review_answers` to what it reads. Under *"Deliberately not covered"* add: building the answer prompt and consuming the pairs, which are `host/loop_prompts.py`'s and `host/loop_answers.py`'s.
- [ ] `tests/test_loop_entry.py`. Plant a meta row with `questions_origin` in the test, its graph from `tests/entry_loop_graph.py` → `entry_loop_graph(…, generator=…, meta_review=…)`, and a real `git init` repository under `tmp_path` so a committed index can exist. Cases:
  - `Bg` `[ ]`, no pair: `StartLoop("generate")`;
  - `Bg` `[ ]`, a pending answered pair naming the index: `StartLoop("answer")`;
  - the same pair already on the committed index's consumed line: `StartLoop("generate")`;
  - an unanswered question raised by `task_branch_review questions_push`: `LoopStillParked("questions_push")`;
  - `Bg` `[x]`, `Bm` `[ ]`: `StartLoop("meta_flip")`;
  - `Bg`, `Bm` `[x]` with an open finding: `StartLoop("pick")`;
  - all three resolved and the index all `[x]`: `LoopDone`;
  - `Bg` `[-]` with `Bm` `[ ]`: the `RecordError`, its exact text asserted;
  - a `PARITY_ROW` case confirming its `[-]` message is unchanged.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_entry.py` passes, the existing cases unchanged.
- The answered-pair arm reads the pending pairs only while `Bg` is open, so a committed review never re-runs its writer.

**Deviations from plan:**
- The meta row's graph is `entry_loop_document(…, generator=…, meta_review=…)` with its `flow` set to `task_branch_review`, then `graphscene.load_graph`, rather than `entry_loop_graph(…)`. `entry_loop_graph` fixes the flow at `entry_loop`, and `call_failures.origin_node` only resolves `task_branch_review questions_push` when `graph.flow` is `task_branch_review`. Without the rename, the `LoopStillParked("questions_push")` case could not be planted with the real origin.

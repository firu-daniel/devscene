### Task 21 — Rebuild the canonical review graph and its agreement check on the one commit route

**Goal:** `entry_loop_document` builds the graphs Task 2 ships, and the agreement check no longer requires the routes Task 2 removed.

**Depends on:** Task 2 — in `task_parity_review`, `task_architecture_review` and `task_skeptic_review`, `PASS` goes to `commit_review`; there is no `pass_flip` node, no `flip_review_entry` function and no `pass_questions` outcome; the skeptic graph's `questions` covers both verdicts. Their key order is the previous order with those entries deleted.

**What this unblocks.** Task 22 deletes `FLIP_REVIEW_ENTRY` and `PASS_QUESTIONS_OUTCOME` from `host/entry_loop.py`. These test-support files are their last importers outside that module and its own suite, so this task removes every use.

### Targets

- `devscene-flow-host/tests/entry_loop_graph.py`
- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_entry_loop_graph.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] `entry_loop_graph.py`: `generate`'s `PASS` goes to `COMMIT_REVIEW_NODE` in the `generator=` variant; in the `verdicts=True` variant `generate` and `answer` send `PASS` there and have no `pass_questions`. Drop `PASS_FLIP_NODE`, both `pass_flip` nodes, the `flip_review_entry` declarations and the `pass_questions` outcome. The error text *"generator needs closes_row: the PASS route ends at close"* stays true through `pick`; keep it.
- [ ] Rewrite that module's docstring bullets for the `generator=` and `verdicts=True` variants. `verdicts=True` now differs from the meta-reviewed variant in its outcomes (`PASS` / `FAIL` for `returned`) and in `PASS` skipping `meta`.
- [ ] `core_agreement.py`: remove `_pass_question_park_violations`, its call, the `_OWED_PARK` row for `FLIP_REVIEW_ENTRY` and the two imports, and the docstring sentences that state them. The rule that `questions_push`'s `pushed` binds `<review_ask>` stays and now covers both verdicts.
- [ ] `test_entry_loop_graph.py`: the two `pass_flip` assertions become assertions that no generator graph has the node and that `PASS` reaches `commit_review`. Add a run-mode walk over the `generator=` variant with a `PASS` and an index with no entry: the trail is `generate`, `commit_review`, `review_push`, `pick`, `close`, `close_push`, with no `implement`.
- [ ] `test_core_agreement.py`: delete the three `pass_questions` cases and its docstring mention; add one proving a skeptic graph whose `questions_push` `pushed` edge routes to a node is still found.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_entry_loop_graph.py` and the same with `tests/test_core_agreement.py` pass, the shipped-graph equality cases included.
- `git grep -nE "PASS_QUESTIONS|pass_questions|FLIP_REVIEW_ENTRY|flip_review_entry|pass_flip" -- devscene-flow-host/tests/entry_loop_graph.py devscene-flow-host/tests/core_agreement.py` returns no hit.

### Task 9 — The canonical block gains the meta-reviewed generator; hold `task_branch_review.graph.json` to it

**Goal:** `devscene-flow-host/tests/entry_loop_graph.py` is the one place the per-entry loop graph is built, since GraphScene has no include construct. Extend it with the meta-reviewed, question-parking generator variant, and hold the shipped `cli/templates/scripts/flows/task_branch_review.graph.json` to it byte for byte, as the existing review graphs are held.

**Depends on:**
- Task 1, which wrote `task_branch_review.graph.json`. That file's nine generator nodes, its `vocabulary`, `entries`, `counters` and key order are the specification this generator must reproduce exactly. Read it; Task 1's per-task description of it is the same specification.
- Task 7, for `host/entry_loop.py` → `ANSWER_NODE`, `REVISE_NODE`, `META_NODE`, `META_FLIP_NODE`, `META_COUNTER`, `REVIEW_ASK_BINDING`, `RETURNED_OUTCOME`, `QUESTIONS_OUTCOME`, `COMMIT_QUESTIONS` and `FLIP_META_ENTRY`.

**Where this task stops.** It changes the test-side generator and the graph test only. If the generator cannot reproduce Task 1's file, do not edit that file — it is Task 1's. Record the difference as a blocker naming the key. Core agreement over the graph is Task 16's. The new node ids that only the graph knows become constants in this module, beside `COMMIT_REVIEW_NODE`: `COMMIT_QUESTIONS_NODE = "commit_questions"` and `QUESTIONS_PUSH_NODE = "questions_push"`. `REVIEW_PUSH_NODE` already exists. The ids the host also needs — `ANSWER_NODE`, `REVISE_NODE`, `META_NODE`, `META_FLIP_NODE` — are imported from `host/entry_loop.py`, never redefined. Task 16 imports these.

### Targets

- `devscene-flow-host/tests/entry_loop_graph.py`
- `devscene-flow-host/tests/test_entry_loop_graph.py`

**Work:**

- [ ] `entry_loop_document` gains `meta_review: tuple[str, str, str] | None = None` — the meta-reviewer's `(agent, heartbeat, promptSource)` — valid only with `generator`. Otherwise it is a `ValueError` (`"meta_review needs generator: the meta-review checks the generator's index"`). With it, the generator's three-tuple becomes `(agent, heartbeat, promptSource)` for `generate`, and the variant adds:
  - outcomes `returned` then `questions` after `FAIL`;
  - the `<review_ask>` interrupt binding after `<ask>`, `resumeOutcome` `answered`;
  - functions `commit_questions` and `flip_meta_entry` in place of `flip_review_entry`;
  - entries `generate`, `answer`, `meta_flip`, `pick`;
  - counter `meta` (cap `META_CAP = 5`) after `redo`.
- [ ] Add `_meta_generator_nodes(generator, meta_review)`, building `generate`, `answer`, `revise`, `meta`, `commit_questions`, `questions_push`, `commit_review`, `meta_flip` and `review_push` in that order, exactly as the shipped file has them:
  - `answer` and `revise` dispatch the generator's agent with no `promptSource`; `answer`'s heartbeat is `[B · review-plan · answers] → <agent>`, and `revise` takes the generator's heartbeat;
  - `meta`'s `FAIL` increments `meta` with its `onCap` summary `the review plan did not pass its meta-review in {cap} iterations`;
  - `questions_push`'s `pushed` is the `<review_ask>` binding edge resuming at `answer`.

  The heartbeat phase strings are the shipped file's: build them from the arguments, never retype them.
- [ ] Restate the module docstring's rule bullets for the new keyword: which nodes, outcomes, bindings, functions, entries and counter it adds and in what order. Its *"Deliberately not covered"* list is unchanged.
- [ ] `tests/test_entry_loop_graph.py`:
  - add `task_branch_review` to the shipped-graph table. The file must equal `entry_loop_document(review=False, already_passing_closes=False, closes_row=True, generator=(…), meta_review=(…))` with its `flow` and `description` replaced, compared as the existing rows are compared;
  - add a case that `meta_review` without `generator` is the `ValueError`;
  - add a case that `entry_loop_graph(…, meta_review=…)` loads through `graphscene.load_graph`, so GraphScene's static checks pass on it.

  The expected tuples in the table are literals copied from the shipped file. Update the module's header sentence that lists the shipped graphs.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_entry_loop_graph.py` passes, the `task_branch_review` row included.
- The three existing shipped graphs still compare equal, unchanged.
  - **Deviations from plan:** Per the answered escalation `harness-runs/clarifications/feat_branch_review_driver/answer_1.md` ("Apply the same strings in Tasks 9 and 15"), and the shipped `task_branch_review.graph.json` Task 1 wrote from it, there is no `meta` counter and no `META_CAP`. The counters are unchanged, and `meta`'s `FAIL` increments `iteration`. `META_COUNTER` is therefore not imported. `answer`'s heartbeat is `[B · review-plan · answers · iter {iteration}] → branch-reviewer`, not `[B · review-plan · answers] → <agent>`. It is built from the generator's heartbeat by inserting ` · answers` before ` · iter ` (a `ValueError` when that mark is absent).
  - **Deviations from plan:** The shipped file orders functions `commit_review`, `commit_questions`, `flip_meta_entry`, so `commit_review` stays and the meta variant replaces only `flip_review_entry`. Implemented as the file has it.

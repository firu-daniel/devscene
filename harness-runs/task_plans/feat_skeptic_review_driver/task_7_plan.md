### Task 7 — The canonical block gains the clean-pass meta-reviewed generator; hold `task_skeptic_review.graph.json` to it

**Goal:** `devscene-flow-host/tests/entry_loop_graph.py` → `entry_loop_document` builds the skeptic review's shape, and `tests/test_entry_loop_graph.py` holds the shipped `cli/templates/scripts/flows/task_skeptic_review.graph.json` to it, as it holds `task_branch_review.graph.json` to the `meta_review=` variant. GraphScene has no include construct, so this generator is the one place the loop is built.

**Depends on:**
- Task 1, which ships `task_skeptic_review.graph.json`. Its shape is restated in **The variant** below; where the two differ, Task 1's file is what ships and this generator must reproduce it.
- Task 6, which adds `PASS_QUESTIONS_OUTCOME: Final = "pass_questions"` to `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`. Import it from there; never retype the literal.

**The variant.** A new keyword `verdicts: bool = False`, valid only with `meta_review` (a `ValueError` otherwise, worded like the existing `meta_review needs generator` refusal). With it, the `meta_review=` variant changes in exactly these ways:
- `vocabulary.outcomes`: no `returned`; after `FAIL` come `questions` then `pass_questions`.
- `vocabulary.functions`: `flip_review_entry` (`FLIP_REVIEW_ENTRY`) sits between `commit_review` and `commit_questions`.
- `generate` and `answer` route `PASS` to `pass_flip`, `FAIL` to `meta`, `questions` to `commit_questions`, `pass_questions` to `<review_ask>` resuming at `answer`, then `blocker` and `error` to `<escalate>`, in that order. `revise` routes `PASS` and `FAIL` to `meta`, `questions` to `commit_questions`, then `blocker` and `error`; it has no `pass_questions`.
- A `pass_flip` node (`flip_review_entry`) sits after `commit_review` and before `meta_flip`: `committed` → `meta_flip`; `landed_wrong` and `error` → `<ask>` resuming at `pass_flip`.
- Everything else — `meta`, `commit_questions`, `questions_push`, `commit_review`, `meta_flip`, `review_push`, the loop from `pick` to the terminal, the counters, the entries and the bindings — is the `meta_review=` variant's, unchanged.

**Where this task stops.** The test-support generator and its test. These belong to other tasks; do not edit their files:
- the shipped graph: Task 1;
- the agreement checks over it: Task 9.

### Targets

- `devscene-flow-host/tests/entry_loop_graph.py`
- `devscene-flow-host/tests/test_entry_loop_graph.py`

**Work:**

- [ ] `entry_loop_graph.py`: add `verdicts` to `entry_loop_document` and `entry_loop_graph` (passed through), implementing **The variant**. Keep the `meta_review=` variant's output byte-identical when `verdicts` is `False`. Add a docstring bullet in the shape of the `meta_review=` one, stating the variant.
- [ ] `test_entry_loop_graph.py`: add `task_skeptic_review`'s generator and meta-review triples — `("skeptic-reviewer", "[C2 · skeptic-review · iter {iteration}] → skeptic-reviewer", <C2.1 promptSource>)` and `("review-plan-reviewer", "[C2 · meta-review · iter {iteration}] → review-plan-reviewer", <C2.2 promptSource>)`, the promptSource strings as Task 1's file has them — beside `task_branch_review`'s, and a case that the shipped file equals `entry_loop_document(review=False, already_passing_closes=False, closes_row=True, generator=…, meta_review=…, verdicts=True)` with its `flow` and `description` replaced by the file's.
- [ ] Same file: a case that `verdicts=True` without `meta_review` is the `ValueError`, and a case that `task_branch_review.graph.json` still equals the variant with `verdicts` left `False`. Update the file's header to name the new shipped graph.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_entry_loop_graph.py` passes.

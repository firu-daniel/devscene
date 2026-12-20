### Task 8 — Send each layer's failed review back to its implementer

**Goal:** Make the loop's prompts and its executor work when the failed review was made before this drive, and make a verdict count only with its review file.

**Depends on:** Task 7, which gives `LayerReviews` (`host/layer_reviews.py`): `latest(entry, layer) -> str | None`, the repo-relative path of the layer's latest failed uncommitted review, and `record(entry, layer, file)`, which the executor calls on each failed review.

`host/loop_prompts.py` already builds the review prompt and the `Fix <heading> per <findings_file> …` prompt. It remembers the findings file in `FindingsMemory`, which is empty at the start of a drive. Two cases need the files instead:

- The walk goes on at the `limit` node after an answered failure, with the fix iteration above 0. The prompt must still name the failed review.
- The fix starts again from its first layer because its edits were undone. The implementer must implement the whole fix, and should know what the last review of that layer objected to.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_templates/earlier_review.md` (new)
- `devscene-flow-host/tests/test_loop_prompts.py`

**Work:**

- [ ] `LoopPromptBuilder` and `EntryLoopExecutor` each take `reviews: LayerReviews | None = None`. With `None`, every prompt and result is what it is today.
- [ ] A fix iteration with nothing in `FindingsMemory` for the layer uses `reviews.latest(entry, layer)`. With neither, the existing `ValueError` stands.
- [ ] An implementer prompt at iteration 0 whose layer has a `latest` review gets one more line after the row's extras, from `earlier_review.md`: `The last review of this layer failed, and the edits it reviewed were undone: <findings_file>. Implement the whole fix, and resolve that review's Must Fix items.`
- [ ] With `reviews` set, a reviewer's `PASS` or `FAIL` must name a file that exists in the fix's findings folder. A blank path is `Failed("infra", "<outcome> carries no findings_file")`, and a path that is elsewhere or has no file is `Failed("infra", "<outcome> named <path> but wrote no review file there")`, so the review runs again. A `FAIL` that passes the check calls `reviews.record`.
- [ ] Tests for each case, and one showing that a task row's prompts and results are unchanged.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_prompts.py` passes.
- The new template is read as package data through `loop_template`, and no other template changed.
- `host/layer_reviews.py` does not import `host/loop_prompts.py`, so there is no import cycle.

### 2. The implementer is told the layer's last review failed when a later review passed

**File:** `devscene-flow-host/src/devscene_flow_host/host/loop_templates/earlier_review.md` — "The last review of this layer failed"

**Problem.** An interrupted fix is undone and run again whole. `LoopPromptBuilder` then adds this template to a layer's first implementer prompt whenever `LayerReviews.latest` names a file. `latest` is the layer's latest *failed* uncommitted review, not its latest review.

On a fix over two layers, the first layer can fail, be fixed and pass, and the drive can then be killed in the second layer. The next drive tells the first layer's implementer that its last review failed, though its last review passed.

A probe over `tests/fix_item_drive_run.py` showed this (`bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/probe_fix_closes.py`). `review_0.md` failed, the next review passed, and the drive was killed in the second layer's implementer. The resumed prompt read "The last review of this layer failed, and the edits it reviewed were undone: …/review_0.md."

It is a Should Fix. The instruction that follows is still right, because the edits that resolved that review were undone with the rest.

**Fix.** Make the sentence true in both cases. The template becomes this one line:

```
An earlier review of this layer failed, and all of this layer's edits have since been undone: <findings_file>. Implement the whole fix, and resolve that review's Must Fix items.
```

Change the same literal in the two tests that hold it:

- `devscene-flow-host/tests/test_loop_prompts.py` — "The last review of this layer failed, and the edits it reviewed were undone: "
- `devscene-flow-host/tests/test_user_review_fixes_drive.py` (`test_the_limits_answer_reaches_its_own_fix_and_starts_the_limit_again`) — the same text

Leave `LayerReviews.latest` as it is: a fix iteration reads it too, and the implementer needs that file.

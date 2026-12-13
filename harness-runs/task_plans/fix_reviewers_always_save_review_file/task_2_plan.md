### Task 2 — Route a review's `PASS` through the review commit in the three verdict graphs

**Goal:** In the parity, architecture and skeptic review graphs a `PASS` commits the saved review file exactly as a `FAIL` does, and the separate no-file routes are gone.

**The route after this task.** Every reviewer saves its index, also when it finds nothing. So `PASS` goes to `commit_review`, whose commit carries the generating entry's tick. The walk then reaches `pick`, which finds no `[ ]` entry, answers `done`, and goes to `close`. No implementer runs.

**What the host does with it.** Task 20 makes the executor return only outcomes these graphs declare. Task 21 rewrites the canonical generator, `devscene-flow-host/tests/entry_loop_graph.py`, whose test requires each shipped file to equal its output, key order included. Task 22 removes the `flip_review_entry` function. Delete and retarget in place; reorder nothing.

### Targets

- `cli/templates/scripts/flows/task_parity_review.graph.json`
- `cli/templates/scripts/flows/task_architecture_review.graph.json`
- `cli/templates/scripts/flows/task_skeptic_review.graph.json`

The copies under `scripts/flows/` are `init` output and are not edited.

**Work:**

- [ ] Parity and architecture graphs: `nodes.generate.outcomes.PASS.to` becomes `commit_review`; delete the `pass_flip` node; delete `"flip_review_entry": {}` from `vocabulary.functions`, leaving `commit_review` last.
- [ ] Skeptic graph: `PASS` at `generate` and at `answer` goes to `commit_review`. `revise` is unchanged: its `PASS` and `FAIL` both go to `meta`. Delete the `pass_flip` node and `flip_review_entry` from `vocabulary.functions`, which then reads `pick_entry`, `advance_layer`, `commit_entry`, `push_branch`, `flip_row_entry`, `commit_review`, `commit_questions`, `flip_meta_entry`.
- [ ] Skeptic graph: delete the outcome `pass_questions` from `vocabulary.outcomes` and from `generate` and `answer`. Questions on a `PASS` and on a `FAIL` are now the one outcome `questions`, going to `commit_questions`, because both have an index to commit.
- [ ] Rewrite each `description` to the new route. Parity and architecture: either verdict commits the index with the `A1.5g` / `A2g` tick; a `FAIL` then walks the fix loop over its findings, a `PASS` has none; then the `A1.5f` / `A2f` flip and its push. Skeptic: a question-free `PASS` commits the index with the `C2g` tick and runs no meta-review; questions on either verdict commit the index with no tick, push it and park; the rest of the description stands.

**Verification:**

- `git grep -nE "pass_flip|flip_review_entry|pass_questions|writes no file" -- cli/templates/scripts/flows` returns no hit.
- Each file parses as JSON, every `to` names an existing node, and every name in `vocabulary.functions` is bound by a node.
- `git diff -- cli/templates/scripts/flows` shows only the deletions, the retargeted `PASS` edges and the three descriptions.

### 1. The walker document cites `host/reviewers.py` as what numbers the Phase B meta-review files, but no code there does

**File:** `docs/flow-graph-walker.md` (`### Phases B and C — the branch review row`, the bullet opening "**Meta-review files take the next free index**") — "`host/reviewers.py`, over `records/round_files.py` → `next_review_index`"

The bullet says the branch review row's meta-review file index comes from `host/reviewers.py`, over `next_review_index`. That is not true for this row. `host/reviewers.py` → `review_iteration` computes a next free index only for a graph `DispatchNode` that declares a `findingsFolder`, and it is reached from the planning walk. The `meta` node in `cli/templates/scripts/flows/task_branch_review.graph.json` declares no `findingsFolder`, so `review_iteration` never runs for it.

For this row the index is computed in `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py` → `LoopPromptBuilder._meta_prompt`. It calls `next_review_index` on the rendered `MetaReview.folder` and fills `<meta_review_index>` in the B.2 block. The module's own docstring states this ("`<meta_review_index>` — `records/round_files.py` → `next_review_index` over the rendered `meta.folder`"). A maintainer who follows the bullet to find or change the meta-review numbering opens the wrong module.

This was confirmed by reading only, with no probe: `host/reviewers.py` → `review_iteration` (its `found.findings_folder is None` early return) and `host/loop_prompts.py` → `_meta_prompt`.

**Fix:** in that bullet, replace the parenthesised citation

```
(`CODE_REVIEW_ROW` → `MetaReview.folder`; `host/reviewers.py`, over `records/round_files.py` → `next_review_index`)
```

with

```
(`CODE_REVIEW_ROW` → `MetaReview.folder`; `host/loop_prompts.py` → `LoopPromptBuilder`, over `records/round_files.py` → `next_review_index`)
```

Leave the rest of the bullet as it is. The change is prose only, so the fix runs no test.

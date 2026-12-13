### 1. A clean branch review is never told to write the per-layer clean-pass rationale its meta-review requires

**File:** `plugin/agents/branch-reviewer.md` (`## Output contract` → **Files you write:** item 1) — "The **Context** paragraph — branch, date, what was reviewed"

This branch makes `review-plan-reviewer` accept a review with no finding: an index with no `[ ]` entry is now correct when it lists no pointer and there is no finding file. One of its other checks still applies to that index. `plugin/agents/review-plan-reviewer.md` → `### Missed checks (Must Fix when applicable to the diff)` says:

> For each `layers[]` entry whose `path` (from `<layer_path_map>`) the diff touched, the review must show at least one finding, or an explicit clean-pass rationale, drawn from that entry's `conventions` document.

A review with no finding has to carry that rationale for every touched layer. Nothing tells `branch-reviewer` to write it:

- The **Context** bullet asks for the branch, the date, what was reviewed, the exclusion count and the headline conclusions on tests, the sweep and parity.
- The sentence this branch added ("With no finding, write the index in the split-index shape of `review_files.md` → `## A file with no finding`") points at a shape that says only "its `## Context` paragraph".

A clean index written as instructed therefore gives the meta-reviewer a Must Fix. Its `FAIL` re-dispatches `branch-reviewer` for a round that only adds the missing sentence. The task prompt asks for a meta-review of a review that found nothing to pass, without dispatching the author again. The driver test `devscene-flow-host/tests/test_branch_review_drive.py` (`test_a_branch_review_that_found_nothing_is_meta_reviewed_and_no_implementer_runs`) cannot show the gap, because its agents are stubs.

This is a Should Fix because the loop recovers on the next iteration. The cost is an extra meta-review round, not a wrong result.

**Fix:** in `plugin/agents/branch-reviewer.md` → `## Output contract`, in the **Context** bullet of item 1, replace

```
and parity when `phases.parity` is `true`). In two-pass mode this reflects the merged Pass 1 plus carry-overs.
```

with

```
and parity when `phases.parity` is `true`), then, for each layer the diff touched that has no finding, one line naming the checks of its conventions document that came back clean. In two-pass mode this reflects the merged Pass 1 plus carry-overs.
```

Change nothing in `plugin/agents/review-plan-reviewer.md` or `plugin/instructions/review_files.md`: the rule already has its owner in the first, and the second's shape already leaves the Context's content to each reviewer.

`plugin/agents/branch-reviewer.md` is covered by the `plugin/**/*.md` and `plugin/agents/*.md` entries of `devscene.config.json` → `treeGuards`.

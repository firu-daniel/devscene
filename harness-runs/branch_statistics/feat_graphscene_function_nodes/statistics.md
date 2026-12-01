# Branch statistics: feat_graphscene_function_nodes

## Summary

- `success_rate`: **`100%`**: the headline metric.
- `story_points_total`: `225`: the denominator, the sum of every task's `_(points: <N>)_` story-point estimate in the story index's `## Phase 2 Readiness — Ordered Fix List`.
- `issue_cost_total`: `0`: the subtraction, the sum of each user-review observation's severity weight in story-point units. No user review exists yet.
- `story_plan_tasks`: `13`: the raw count of `## Phase 2 Readiness — Ordered Fix List` task entries, kept for reference.
- `user_review_issues`: `0`: the raw count of observations across all `feat_graphscene_function_nodes_review*.md` user-review files, kept for reference.

Formula:

```
success_rate = round(clamp((story_points_total - issue_cost_total) / story_points_total, 0, 1) * 100, 1) percent
```

Worked example: `round(clamp((225 - 0) / 225, 0, 1) * 100, 1)` = `100.0`. The "no issues" rule below records it as `100%`.

Edge cases (the formula always computes the rate first, and these rules then adjust it):

- **No issues:** when `issue_cost_total` is `0` (no user review yet, or a fully clean review), the rate is `100%`.
- **Clamped at zero:** when `issue_cost_total > story_points_total` (the weighted defect load exceeds the planned story points), the raw value goes negative. The rate is **clamped to `0%`** and never recorded as a negative number. The rate never exceeds `100%`.
- **No points:** when `story_points_total` is `0`, the rate is recorded as `n/a` because it cannot divide by zero. Only a story index with **zero** task entries reaches this case. A story index that has tasks but no `_(points: …)_` tags falls back to the legacy task-count denominator (see below), so it still produces a number.
- **No points tags (back-compat fallback):** when the story index has task entries but **none** carry a `_(points: …)_` tag, `story_points_total` falls back to `story_plan_tasks` and `## Notes` records that points were unavailable.

## Counts breakdown

The raw numbers for each source and the cost of each issue are kept, so the metric can be refined later without re-deriving them.

- **Story-index source:** `story_points_total`: `225`, `story_plan_tasks`: `13`
  - Counted from `harness-runs/story_plans/feat_graphscene_function_nodes_story_plan.md`: the `N. [x] **Task K** — … _(layer: …)_ _(points: <N>)_` entries under its `## Phase 2 Readiness — Ordered Fix List`, with `[ ]` and `[x]` counted alike. All 13 entries are `[x]`.
    - Count: `awk '/## Phase 2 Readiness — Ordered Fix List/{f=1;next} /^## /{f=0} f' <story_index> | grep -cE '^[0-9]+\.\s*\[[ x]\]\s*\*\*Task'` → `13`
    - Sum: `… | grep -oE '_\(points: *[0-9]+\)_' | grep -oE '[0-9]+' | awk '{s+=$1} END{print s+0}'` → `225`
  - Points per task, from the `_(points: <N>)_` tag on each entry, summed:
    - Task 1: `20`
    - Task 2: `20`
    - Task 3: `15`
    - Task 4: `20`
    - Task 5: `20`
    - Task 6: `15`
    - Task 7: `10`
    - Task 8: `20`
    - Task 9: `20`
    - Task 10: `15`
    - Task 11: `20`
    - Task 12: `15`
    - Task 13: `15`
    - **sum (`story_points_total`)**: `225`
  - `dispositioned_points`: `0`. No commit in `origin/dev..HEAD` (`git log --format='%h %s%n%b' origin/dev..HEAD`, base `origin/dev` from `defaultBranch`) carries the `record disposition of ` record. So no unit on this branch was closed without a fix, and no unpointed tokens were matched.
  - Back-compat fallback: did not fire, because every entry carries a `_(points: …)_` tag.
- **User-review source:** `user_review_issues`: `0`, `issue_cost_total`: `0`
  - Glob `harness-runs/user_reviews/feat_graphscene_function_nodes_review*.md`, excluding `_fix_plan` matches: no files matched. This is the pre-user-review write, so no file was counted under any enumeration arm, and no observation was weighted.
  - **total**: `0` observations → `issue_cost_total` `0`
  - Each file's observation count comes from the first of four arms that returns a non-zero count. The arms are never summed:
    1. Numbered `##`–`####` headings with required trailing punctuation: `grep -cE '^#{2,4} +[0-9]+[.):]'`.
    2. Top-level numbered or bulleted list items: `grep -cE '^[0-9]+\.|^[-*][[:space:]]'`.
    3. An explicit per-observation marker the file itself uses, with the matching grep recorded.
    4. `1`, for a file with no enumeration of any kind.
  - Each observation is weighted in story-point units:
    - **Major** `15`: an explicit `[major]` marker, or the observation describes a broken or incorrect user-facing flow, a missing or client-only authorization gate, data loss, corruption or unprotected data, or a whole ported behaviour that is absent. The deciding phrase is quoted beside the observation.
    - **Trivial** `2`: an explicit `[trivial]` marker.
    - **Minor** `5`: the default for every other observation.

## Status

- status: `pre-user-review`. This file was written right after the branch (code) review, before any user review, so `issue_cost_total` is `0` and the rate is `100%`.
- last_updated: `2026-12-02`

## Notes

This is a deliberately basic estimate of the agentic workflow's success rate, weighted by story points. The headline rate is `(story_points_total - issue_cost_total) / story_points_total`.

- **The denominator** is the sum of the story-plan tasks' story-point estimates. It measures the scope the agent committed to, weighted by effort rather than by raw task count.
- **The subtraction** is the severity-weighted cost of user-review observations, meaning defects found after the workflow finished. Each observation costs Minor `5` by default. It costs Major `15` on an explicit marker or a documented broken-flow, security, data-integrity or missing-behaviour classification, with the deciding phrase quoted in the breakdown. It costs Trivial `2` only on an explicit marker.

The raw counts (`story_plan_tasks`, `user_review_issues`) and the per-issue costs under `## Counts breakdown` are kept, so the metric can be refined later without losing the raw data. No unit on this branch was closed via the dispositioned outcome (`dispositioned_points` is `0`), so every point in the denominator corresponds to a delivered fix.

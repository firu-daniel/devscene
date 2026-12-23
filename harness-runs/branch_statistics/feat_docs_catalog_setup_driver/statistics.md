# Branch statistics: feat_docs_catalog_setup_driver

## Summary

- `success_rate`: **`100%`** — headline metric.
- `story_points_total`: `199` — denominator (sum of every task's `_(points: <N>)_` story-point estimate in the story index's `## Phase 2 Readiness — Ordered Fix List`).
- `issue_cost_total`: `0` — subtraction (sum of each user-review observation's severity weight, in story-point units).
- `story_plan_tasks`: `15` — retained raw count of `## Phase 2 Readiness — Ordered Fix List` task entries.
- `user_review_issues`: `0` — retained raw count of observations across all `feat_docs_catalog_setup_driver_review*.md` user-review files.

Formula:

```
success_rate = round(clamp((story_points_total - issue_cost_total) / story_points_total, 0, 1) * 100, 1) percent
```

This branch: `round(clamp((199 - 0) / 199, 0, 1) * 100, 1)` = `100%`.

Edge cases (the rate is always computed via the formula, then adjusted by these rules):

- **No issues** — when `issue_cost_total` is `0` (no user review yet, or a fully clean review) the rate is `100%`. This rule applies here.
- **Clamped at zero** — when `issue_cost_total > story_points_total`, the raw value goes negative; the rate is **clamped to `0%`** rather than recorded as a negative number. The rate never exceeds `100%`.
- **No points** — when `story_points_total` is `0` the rate is recorded as `n/a` (cannot divide by zero). This is only reachable when the story index has **zero** task entries.
- **No points tags (back-compat fallback)** — when the story index has task entries but **none** carry a `_(points: …)_` tag, `story_points_total` falls back to `story_plan_tasks` and `## Notes` records that points were unavailable.

## Counts breakdown

Per-source raw numbers and per-issue costs are retained so the metric can be refined later without re-deriving them.

- **Story-index source** — `story_points_total`: `199`, `story_plan_tasks`: `15`
  - counted from `harness-runs/story_plans/feat_docs_catalog_setup_driver_story_plan.md` (the `N. [ ] **Task K** — … _(layer: …)_ _(points: <N>)_` entries under its `## Phase 2 Readiness — Ordered Fix List`, counting `[ ]` and `[x]` alike).
  - per-task points (`_(points: <N>)_` tag on each entry), summed:
    - Task 1: `10`
    - Task 2: `15`
    - Task 3: `15`
    - Task 4: `15`
    - Task 5: `15`
    - Task 6: `10`
    - Task 7: `20`
    - Task 8: `15`
    - Task 9: `8`
    - Task 10: `8`
    - Task 11: `20`
    - Task 12: `15`
    - Task 13: `8`
    - Task 14: `10`
    - Task 15: `15`
    - **sum (`story_points_total`)**: `199`
  - `dispositioned_points`: `0` — no commit in `origin/dev..HEAD` carries the `record disposition of ` record, so no task here was closed without a fix.
  - Back-compat fallback: not used; every entry carries a `_(points: …)_` tag.
- **User-review source** — `user_review_issues`: `0`, `issue_cost_total`: `0`
  - `harness-runs/user_reviews/feat_docs_catalog_setup_driver_review*.md`: no file matches, so no enumeration arm or grep was run and no observation was weighted.
  - **total**: `0` observations → `issue_cost_total` `0`
  - Severity-weight rule, in story-point units: **Major** `15` (explicit `[major]` marker, or the observation describes a broken/incorrect user-facing flow, a missing/client-only authorization gate, data loss/corruption/unprotected data, or an absent whole ported behaviour), **Minor** `5` (the default), **Trivial** `2` (explicit `[trivial]` marker).

## Status

- status: `pre-user-review` — this file was written right after the branch (code) review with no user review yet (`issue_cost_total` `0` → `100%`).
- last_updated: `2026-12-23`

## Notes

This is a deliberately basic but points-weighted estimate of the agentic-workflow success rate. The headline rate is `(story_points_total - issue_cost_total) / story_points_total`: the denominator is the sum of the story-plan tasks' story-point complexity estimates, and the subtraction is the severity-weighted cost of user-review observations (defects found after the workflow finished). The retained raw counts (`story_plan_tasks`, `user_review_issues`) and per-issue costs under `## Counts breakdown` let the metric be refined later without losing the raw data. The `100%` here reflects that no user review exists yet, not that one came back clean.

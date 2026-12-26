# Branch statistics: feat_terminal_review_round_planning_on_graphs

## Summary

- `success_rate`: **`100%`** — headline metric.
- `story_points_total`: `469` — denominator (sum of every task's `_(points: <N>)_` story-point estimate in the story index's `## Phase 2 Readiness — Ordered Fix List`).
- `issue_cost_total`: `0` — subtraction (sum of each user-review observation's severity weight, in story-point units).
- `story_plan_tasks`: `31` — retained raw count of `## Phase 2 Readiness — Ordered Fix List` task entries.
- `user_review_issues`: `0` — retained raw count of observations across all `feat_terminal_review_round_planning_on_graphs_review*.md` user-review files.

Formula:

```
success_rate = round(clamp((story_points_total - issue_cost_total) / story_points_total, 0, 1) * 100, 1) percent
```

Computed: `round(clamp((469 - 0) / 469, 0, 1) * 100, 1)` = `100%`.

Edge cases (the rate is always computed via the formula, then adjusted by these rules):

- **No issues** — when `issue_cost_total` is `0` (no user review yet, or a fully clean review) the rate is `100%`. This rule applies here: no user review exists yet.
- **Clamped at zero** — when `issue_cost_total > story_points_total` (weighted defect load exceeds the planned story points), the raw value goes negative; the rate is **clamped to `0%`** rather than recorded as a negative number. The rate never exceeds `100%`.
- **No points** — when `story_points_total` is `0` the rate is recorded as `n/a` (cannot divide by zero). This is only reachable when the story index has **zero** task entries; a story index that has tasks but no `_(points: …)_` tags falls back to the legacy task-count denominator (see below), so it still produces a number.
- **No points tags (back-compat fallback)** — when the story index has task entries but **none** carry a `_(points: …)_` tag (an older branch predating story points), `story_points_total` falls back to `story_plan_tasks` (the legacy task-count denominator) and `## Notes` records that points were unavailable.

## Counts breakdown

Per-source raw numbers and per-issue costs are retained so the metric can be refined later without re-deriving them.

- **Story-index source** — `story_points_total`: `469`, `story_plan_tasks`: `31`
  - counted from `harness-runs/story_plans/feat_terminal_review_round_planning_on_graphs_story_plan.md` (the `N. [ ] **Task K** — … _(layer: …)_ _(points: <N>)_` entries under its `## Phase 2 Readiness — Ordered Fix List`, counting `[ ]` and `[x]` alike).
  - per-task points (`_(points: <N>)_` tag on each entry), summed:
    - Task 1: `15`
    - Task 2: `20`
    - Task 3: `8`
    - Task 4: `15`
    - Task 5: `20`
    - Task 6: `20`
    - Task 7: `20`
    - Task 8: `20`
    - Task 9: `20`
    - Task 10: `10`
    - Task 11: `20`
    - Task 12: `15`
    - Task 13: `20`
    - Task 14: `20`
    - Task 15: `15`
    - Task 16: `8`
    - Task 17: `5`
    - Task 18: `15`
    - Task 19: `15`
    - Task 20: `10`
    - Task 21: `10`
    - Task 22: `15`
    - Task 23: `20`
    - Task 24: `15`
    - Task 25: `20`
    - Task 26: `8`
    - Task 27: `10`
    - Task 28: `5`
    - Task 29: `15`
    - Task 30: `20`
    - Task 31: `20`
    - **sum (`story_points_total`)**: `469`
  - `dispositioned_points`: `0` — no commit in `origin/dev..HEAD` records a disposition of a task of this story index. One unpointed match, summed nowhere: `Finding 3` (`9ba9282f0`), a code-review finding.
  - The back-compat fallback did not fire: every entry carries a `_(points: …)_` tag.
- **User-review source** — `user_review_issues`: `0`, `issue_cost_total`: `0` (per user-review file, then summed)
  - No file matches `harness-runs/user_reviews/feat_terminal_review_round_planning_on_graphs_review*.md`, so there is no per-file count, enumeration arm, grep or observation weight to record.
  - **total**: `0` observations → `issue_cost_total` `0`
  - Each observation is weighted in story-point units: **Major** `15` (explicit `[major]` marker, or the observation describes a broken/incorrect user-facing flow, a missing/client-only authorization gate, data loss/corruption/unprotected data, or an absent whole ported behaviour — the deciding phrase is quoted beside the observation), **Trivial** `2` (explicit `[trivial]` marker), **Minor** `5` (the default for every observation without a Major/Trivial classification).

## Status

- status: `pre-user-review` — `pre-user-review` means this file was written right after the branch (code) review with no user review yet (`issue_cost_total` `0` → `100%`); `post-user-review` means it was re-written after user-review fixes, with the issues from the `<branch>_review*.md` files counted and weighted.
- last_updated: `2026-12-27`

## Notes

This is a deliberately basic but points-weighted estimate of the agentic-workflow success rate. The headline rate is `(story_points_total - issue_cost_total) / story_points_total`: the denominator is the sum of the story-plan tasks' story-point complexity estimates (the scope the agent committed to, weighted by effort rather than raw task count), and the subtraction is the severity-weighted cost of user-review observations (defects found after the workflow finished, each costing Minor `5` by default, Major `15` on an explicit marker or a documented broken-flow / security / data-integrity / missing-behaviour classification — with the deciding phrase quoted in the breakdown — and Trivial `2` only on an explicit marker). The retained raw counts (`story_plan_tasks`, `user_review_issues`) and per-issue costs under `## Counts breakdown` let the metric be refined later (e.g., richer per-issue severity triage) without losing the raw data. A unit closed via the unit loop's dispositioned outcome keeps its points in the denominator, so the rate counts them as delivered.

`0` story points closed without a fix (`Finding 3`) — the rate counts them as delivered. `Finding 3` is a code-review finding and carries no points in this denominator.

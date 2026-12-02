# Branch statistics: feat_graphscene_function_nodes

## Summary

- `success_rate`: **`88.9%`** — headline metric.
- `story_points_total`: `225` — denominator (sum of every task's `_(points: <N>)_` story-point estimate in the story index's `## Phase 2 Readiness — Ordered Fix List`).
- `issue_cost_total`: `25` — subtraction (sum of each user-review observation's severity weight, in story-point units).
- `story_plan_tasks`: `13` — retained raw count of `## Phase 2 Readiness — Ordered Fix List` task entries.
- `user_review_issues`: `3` — retained raw count of observations across all `feat_graphscene_function_nodes_review*.md` user-review files.

Formula:

```
success_rate = round(clamp((story_points_total - issue_cost_total) / story_points_total, 0, 1) * 100, 1) percent
```

Worked example: `round(clamp((225 - 25) / 225, 0, 1) * 100, 1)` = `round(88.888…, 1)` = `88.9%`.

Edge cases (the rate is always computed via the formula, then adjusted by these rules):

- **No issues** — when `issue_cost_total` is `0` (no user review yet, or a fully clean review) the rate is `100%`.
- **Clamped at zero** — when `issue_cost_total > story_points_total` (weighted defect load exceeds the planned story points), the raw value goes negative; the rate is **clamped to `0%`** rather than recorded as a negative number. The rate never exceeds `100%`.
- **No points** — when `story_points_total` is `0` the rate is recorded as `n/a` (cannot divide by zero). This is only reachable when the story index has **zero** task entries; a story index that has tasks but no `_(points: …)_` tags falls back to the legacy task-count denominator (see below), so it still produces a number.
- **No points tags (back-compat fallback)** — when the story index has task entries but **none** carry a `_(points: …)_` tag (an older branch predating story points), `story_points_total` falls back to `story_plan_tasks` (the legacy task-count denominator) and `## Notes` records that points were unavailable.

## Counts breakdown

Per-source raw numbers and per-issue costs are retained so the metric can be refined later without re-deriving them.

- **Story-index source** — `story_points_total`: `225`, `story_plan_tasks`: `13`
  - counted from `harness-runs/story_plans/feat_graphscene_function_nodes_story_plan.md` (the `N. [x] **Task K** — … _(layer: …)_ _(points: <N>)_` entries under its `## Phase 2 Readiness — Ordered Fix List`, counting `[ ]` and `[x]` alike; all 13 are `[x]`). Section-scoped `awk` + `grep -cE '^[0-9]+\.\s*\[[ x]\]\s*\*\*Task'` → `13`; section-scoped points extraction summed → `225`.
  - per-task points (`_(points: <N>)_` tag on each entry), summed:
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
  - `dispositioned_points`: `0` — no commit in `origin/dev..HEAD` carries the `record disposition of ` record (`git log --format='%h %s%n%b' origin/dev..HEAD`, case-insensitive match count `0`), so no unit was closed without a fix.
  - (Back-compat: every entry carries a `_(points: …)_` tag, so the fallback to `story_plan_tasks` = `13` did not fire.)
- **User-review source** — `user_review_issues`: `3`, `issue_cost_total`: `25` (per user-review file, then summed)
  - `harness-runs/user_reviews/feat_graphscene_function_nodes_review.md` (the only match of `feat_graphscene_function_nodes_review*.md`; no `_fix_plan` match to drop): `3` observations → cost `25`. Counted by **arm 2, top-level list items** — `grep -cE '^[0-9]+\.|^[-*][[:space:]]' <file>` → `3` (lines 1, 6, 7), arm 1 (`grep -cE '^#{2,4} +[0-9]+[.):]' <file>`) having returned `0`. Each observation's assigned weight beside it:
    1. (line 1) a failed function-node commit restarts planning at `plan_writer` regardless of the ledger → **Major** `15` — deciding phrase: "a failed function-node commit restarts planning at `plan_writer`, whatever the ledger says … That reopens an approved plan and re-runs the review round and the UI loop" (the planning drive works incorrectly end-to-end after a failed commit; the review itself tags it "Must Fix (regression)").
    2. (line 6) "(c) A function node's failure routes to an interrupt that resumes at that same node" → **Minor** `5` (default; no `[major]`/`[trivial]` marker and no Major condition described on its own).
    3. (line 7) "(a) A park raised by a failed function node names that node as its origin" → **Minor** `5` (default, as item 2).
  - **total**: `3` observations → `issue_cost_total` `25`
  - Each file's observation count is the count of whatever top-level enumeration that file uses, taken from the first of four arms to return non-zero and never summed across arms: (1) numbered `##`–`####` headings with required trailing punctuation, `grep -cE '^#{2,4} +[0-9]+[.):]'` — here `0`; (2) top-level numbered/bulleted list items, `grep -cE '^[0-9]+\.|^[-*][[:space:]]'` — here `3`, so arm 2 is this file's count; (3) an explicit per-observation marker the file itself uses, with the matching grep recorded beside the count; (4) `1`, reserved for a file with no enumeration of any kind. Every observation the user wrote is counted and weighted, including any a later fix plan verifies as OK — the count measures what the user found, not what survived triage.
  - Each observation is weighted in story-point units: **Major** `15` (explicit `[major]` marker, or the observation describes a broken/incorrect user-facing flow, a missing/client-only authorization gate, data loss/corruption/unprotected data, or an absent whole ported behaviour — the deciding phrase is quoted beside the observation), **Trivial** `2` (explicit `[trivial]` marker), **Minor** `5` (the default for every observation without a Major/Trivial classification).

## Status

- status: `post-user-review` — `pre-user-review` means this file was written right after the branch (code) review with no user review yet (`issue_cost_total` `0` → `100%`); `post-user-review` means it was re-written after user-review fixes, with the issues from the `feat_graphscene_function_nodes_review*.md` files counted and weighted.
- last_updated: `2026-12-02`

## Notes

This is a deliberately basic but points-weighted estimate of the agentic-workflow success rate. The headline rate is `(story_points_total - issue_cost_total) / story_points_total`: the denominator is the sum of the story-plan tasks' story-point complexity estimates (the scope the agent committed to, weighted by effort rather than raw task count), and the subtraction is the severity-weighted cost of user-review observations (defects found after the workflow finished, each costing Minor `5` by default, Major `15` on an explicit marker or a documented broken-flow / security / data-integrity / missing-behaviour classification — with the deciding phrase quoted in the breakdown — and Trivial `2` only on an explicit marker). The retained raw counts (`story_plan_tasks`, `user_review_issues`) and per-issue costs under `## Counts breakdown` let the metric be refined later (e.g., richer per-issue severity triage) without losing the raw data. A unit closed via the unit loop's dispositioned outcome keeps its points in the denominator; on this branch `dispositioned_points` is `0` and no dispositioned unit was matched.

The review file states one defect in prose, then two un-indented `- (c)` / `- (a)` bullets that describe the decided fix. The fixed arm-2 grep counts those two bullets as observations, and each takes the Minor default, so `10` of the `25` cost points come from the fix description and not from separate defects. A refined metric that counted only the defect would give `issue_cost_total` `15` and a rate of `93.3%`.

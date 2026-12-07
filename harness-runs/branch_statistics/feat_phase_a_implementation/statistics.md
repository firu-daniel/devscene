# Branch statistics: feat_phase_a_implementation

## Summary

- `success_rate`: **`93.0%`** — headline metric.
- `story_points_total`: `215` — denominator (sum of every task's `_(points: <N>)_` story-point estimate in the story index's `## Phase 2 Readiness — Ordered Fix List`).
- `issue_cost_total`: `15` — subtraction (sum of each user-review observation's severity weight, in story-point units).
- `story_plan_tasks`: `15` — retained raw count of `## Phase 2 Readiness — Ordered Fix List` task entries.
- `user_review_issues`: `1` — retained raw count of observations across all `feat_phase_a_implementation_review*.md` user-review files.

Formula:

```
success_rate = round(clamp((story_points_total - issue_cost_total) / story_points_total, 0, 1) * 100, 1) percent
```

Worked example: `round(clamp((215 - 15) / 215, 0, 1) * 100, 1)` = `round(93.0232…, 1)` = `93.0%`.

Edge cases (the rate is always computed via the formula, then adjusted by these rules):

- **No issues** — when `issue_cost_total` is `0` (no user review yet, or a fully clean review) the rate is `100%`.
- **Clamped at zero** — when `issue_cost_total > story_points_total` (weighted defect load exceeds the planned story points), the raw value goes negative; the rate is **clamped to `0%`** rather than recorded as a negative number. The rate never exceeds `100%`.
- **No points** — when `story_points_total` is `0` the rate is recorded as `n/a` (cannot divide by zero). This is only reachable when the story index has **zero** task entries; a story index that has tasks but no `_(points: …)_` tags falls back to the legacy task-count denominator (see below), so it still produces a number.
- **No points tags (back-compat fallback)** — when the story index has task entries but **none** carry a `_(points: …)_` tag (an older branch predating story points), `story_points_total` falls back to `story_plan_tasks` (the legacy task-count denominator) and `## Notes` records that points were unavailable.

## Counts breakdown

Per-source raw numbers and per-issue costs are retained so the metric can be refined later without re-deriving them.

- **Story-index source** — `story_points_total`: `215`, `story_plan_tasks`: `15`
  - counted from `harness-runs/story_plans/feat_phase_a_implementation_story_plan.md` (the `N. [x] **Task K** — … _(layer: …)_ _(points: <N>)_` entries under its `## Phase 2 Readiness — Ordered Fix List`, counting `[ ]` and `[x]` alike; all 15 are `[x]`). Section-scoped `awk … | grep -cE '^[0-9]+\.\s*\[[ x]\]\s*\*\*Task'` → `15`; section-scoped points `awk … | grep -oE '_\(points: *[0-9]+\)_' | grep -oE '[0-9]+' | awk '{s+=$1} END{print s+0}'` → `215`.
  - per-task points (`_(points: <N>)_` tag on each entry), summed:
    - Task 1: `15`
    - Task 2: `15`
    - Task 3: `15`
    - Task 4: `10`
    - Task 5: `10`
    - Task 6: `10`
    - Task 7: `20`
    - Task 8: `15`
    - Task 9: `20`
    - Task 10: `20`
    - Task 11: `15`
    - Task 12: `15`
    - Task 13: `10`
    - Task 14: `10`
    - Task 15: `15`
    - **sum (`story_points_total`)**: `215`
  - `dispositioned_points`: `0` — no commit in `origin/dev..HEAD` carries the `record disposition of ` record (checked with `git log --format='%h %s%n%b' origin/dev..HEAD`), so no task here was closed without a fix and no unit token is listed.
  - (Back-compat: every entry carries a `_(points: …)_` tag, so the fallback did not fire; had it fired, `story_points_total` would have been `story_plan_tasks` = `15`.)
- **User-review source** — `user_review_issues`: `1`, `issue_cost_total`: `15` (per user-review file, then summed)
  - The glob `harness-runs/user_reviews/feat_phase_a_implementation_review*.md` matched one file once `_fix_plan` matches were dropped: `feat_phase_a_implementation_review.md`.
  - `harness-runs/user_reviews/feat_phase_a_implementation_review.md`: `1` observation → cost `15`. Arm 2 (`grep -cE '^[0-9]+\.|^[-*][[:space:]]' <file>`) returns `6`, but five of those items are the un-indented `- ` bullets under the observation's "Leads (to confirm or refute in planning, not rules)" paragraph, which elaborate it rather than report separate defects; corrected by hand to the one numbered observation:
    1. `1.` an answered escalation lost when a Phase A drive ends in a park → **Major** `15` — explicit leading `[major]` tag: *"[major] An answered escalation is lost when a Phase A drive ends in a park."*
  - **total**: `1` observation → `issue_cost_total` `15`
  - Each file's observation count is the count of whatever top-level enumeration that file uses, taken from the first of four arms to return non-zero and never summed across arms: (1) numbered `##`–`####` headings with required trailing punctuation, `grep -cE '^#{2,4} +[0-9]+[.):]'` — here `0`; (2) top-level numbered/bulleted list items, `grep -cE '^[0-9]+\.|^[-*][[:space:]]'` — here `6`, the observation plus its five lead bullets, corrected by hand to `1`; (3) an explicit per-observation marker the file itself uses, with the matching grep recorded beside the count; (4) `1`, reserved for a file with no enumeration of any kind. Every observation the user wrote is counted and weighted, including any a later fix plan verifies as OK — the count measures what the user found, not what survived triage.
  - Each observation is weighted in story-point units: **Major** `15` (explicit `[major]` marker, or the observation describes a broken/incorrect user-facing flow, a missing/client-only authorization gate, data loss/corruption/unprotected data, or an absent whole ported behaviour — the deciding phrase is quoted beside the observation), **Trivial** `2` (explicit `[trivial]` marker), **Minor** `5` (the default for every observation without a Major/Trivial classification).

## Status

- status: `post-user-review` — `pre-user-review` means this file was written right after the branch (code) review with no user review yet (`issue_cost_total` `0` → `100%`); `post-user-review` means it was re-written after user-review fixes, with the issues from the `<branch>_review*.md` files counted and weighted.
- last_updated: `2026-12-07`

## Notes

This is a deliberately basic but points-weighted estimate of the agentic-workflow success rate. The headline rate is `(story_points_total - issue_cost_total) / story_points_total`: the denominator is the sum of the story-plan tasks' story-point complexity estimates (the scope the agent committed to, weighted by effort rather than raw task count), and the subtraction is the severity-weighted cost of user-review observations (defects found after the workflow finished, each costing Minor `5` by default, Major `15` on an explicit marker or a documented broken-flow / security / data-integrity / missing-behaviour classification — with the deciding phrase quoted in the breakdown — and Trivial `2` only on an explicit marker). The retained raw counts (`story_plan_tasks`, `user_review_issues`) and per-issue costs under `## Counts breakdown` let the metric be refined later (e.g., richer per-issue severity triage) without losing the raw data. A unit closed via the unit loop's dispositioned outcome keeps its points in the denominator, so the rate counts them as delivered; here `dispositioned_points` is `0` and no dispositioned unit was matched.

The arm-2 count was first applied literally: five of its six items are the un-indented `- ` bullets of the review's "Leads (to confirm or refute in planning, not rules)" paragraph, which elaborate the single `[major]` observation rather than report separate defects. That gave `user_review_issues` `6`, `issue_cost_total` `40` and `81.4%`. The figures above were corrected by hand to the one observation (`1`, `15`, `93.0%`); a later round numbers its observations as `##` headings so arm 1 counts them.

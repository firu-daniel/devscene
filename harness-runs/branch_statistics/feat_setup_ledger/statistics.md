# Branch statistics: feat_setup_ledger

## Summary

- `success_rate`: **`87.1%`** — headline metric.
- `story_points_total`: `155` — denominator (sum of every task's `_(points: <N>)_` story-point estimate in the story index's `## Phase 2 Readiness — Ordered Fix List`).
- `issue_cost_total`: `20` — subtraction (sum of each user-review observation's severity weight, in story-point units).
- `story_plan_tasks`: `9` — retained raw count of `## Phase 2 Readiness — Ordered Fix List` task entries.
- `user_review_issues`: `4` — retained raw count of observations across all `feat_setup_ledger_review*.md` user-review files.

Formula:

```
success_rate = round(clamp((story_points_total - issue_cost_total) / story_points_total, 0, 1) * 100, 1) percent
```

Worked example: `round(clamp((155 - 20) / 155, 0, 1) * 100, 1)` = `round(87.0967…, 1)` = `87.1%`.

Edge cases (the rate is always computed via the formula, then adjusted by these rules):

- **No issues** — when `issue_cost_total` is `0` (no user review yet, or a fully clean review) the rate is `100%`.
- **Clamped at zero** — when `issue_cost_total > story_points_total` (weighted defect load exceeds the planned story points), the raw value goes negative; the rate is **clamped to `0%`** rather than recorded as a negative number. The rate never exceeds `100%`.
- **No points** — when `story_points_total` is `0` the rate is recorded as `n/a` (cannot divide by zero). This is only reachable when the story index has **zero** task entries; a story index that has tasks but no `_(points: …)_` tags falls back to the legacy task-count denominator (see below), so it still produces a number.
- **No points tags (back-compat fallback)** — when the story index has task entries but **none** carry a `_(points: …)_` tag (an older branch predating story points), `story_points_total` falls back to `story_plan_tasks` (the legacy task-count denominator) and `## Notes` records that points were unavailable.

## Counts breakdown

Per-source raw numbers and per-issue costs are retained so the metric can be refined later without re-deriving them.

- **Story-index source** — `story_points_total`: `155`, `story_plan_tasks`: `9`
  - counted from `harness-runs/story_plans/feat_setup_ledger_story_plan.md` (the `N. [x] **Task K** — … _(layer: …)_ _(points: <N>)_` entries under its `## Phase 2 Readiness — Ordered Fix List`, counting `[ ]` and `[x]` alike; all nine are `[x]`).
  - per-task points (`_(points: <N>)_` tag on each entry), summed:
    - Task 1: `20`
    - Task 2: `15`
    - Task 3: `15`
    - Task 4: `10`
    - Task 5: `20`
    - Task 6: `20`
    - Task 7: `20`
    - Task 8: `15`
    - Task 9: `20`
    - **sum (`story_points_total`)**: `155`
  - `dispositioned_points`: `0` — no commit in `origin/dev..HEAD` (`git log --format='%h %s%n%b' origin/dev..HEAD`) carries the `record disposition of ` record, so no unit here was closed without a fix.
  - (Back-compat: not triggered — every entry carries a `_(points: …)_` tag.)
- **User-review source** — `user_review_issues`: `4`, `issue_cost_total`: `20` (per user-review file, then summed)
  - The glob `harness-runs/user_reviews/feat_setup_ledger_review*.md` matches one file, `feat_setup_ledger_review.md`; no match contained `_fix_plan`, so none was dropped.
  - `harness-runs/user_reviews/feat_setup_ledger_review.md`: `4` observations → cost `20`. Counted by **arm 2, top-level list items** — `grep -cE '^[0-9]+\.|^[-*][[:space:]]' <file>` → `4`, arm 1 (`grep -cE '^#{2,4} +[0-9]+[.):]' <file>`) having returned `0`. The four matches are the numbered item `1.` and the three un-indented `- ` lead bullets beneath it. Each observation's assigned weight beside it:
    1. `ledger_creation.py` → `_TASK_TEMPLATE`: the §1.3 task-ledger template is held as Python string literals; move it into a template file shipped with the package and have `render_ledger` read it → **Minor** `5`
    2. lead: a markdown template file per engine fits better than JSON; the seeding maps and placeholder constants can stay in code → **Minor** `5`
    3. lead: check that the build backend, the `dist/python/` bundle and `init`'s copy carry the new non-`.py` file → **Minor** `5`
    4. lead: the byte-equality test against `### 1.3 Templates` then compares that file → **Minor** `5`
  - **total**: `4` observations → `issue_cost_total` `20`
  - Each file's observation count is the count of whatever top-level enumeration that file uses, taken from the first of four arms to return non-zero and never summed across arms: (1) numbered `##`–`####` headings with required trailing punctuation, `grep -cE '^#{2,4} +[0-9]+[.):]'` — here `0`; (2) top-level numbered/bulleted list items, `grep -cE '^[0-9]+\.|^[-*][[:space:]]'` — here `4`, so arm 2 is this file's count; (3) an explicit per-observation marker the file itself uses, with the matching grep recorded beside the count; (4) `1`, reserved for a file with no enumeration of any kind. The arm and its grep are recorded beside the file's count above. Every observation the user wrote is counted and weighted, including any a later fix plan verifies as OK — the count measures what the user found, not what survived triage.
  - Each observation is weighted in story-point units: **Major** `15` (explicit `[major]` marker, or the observation describes a broken/incorrect user-facing flow, a missing/client-only authorization gate, data loss/corruption/unprotected data, or an absent whole ported behaviour — the deciding phrase is quoted beside the observation), **Trivial** `2` (explicit `[trivial]` marker), **Minor** `5` (the default for every observation without a Major/Trivial classification).

**Why all four took the Minor default.** None carries an explicit `[major]` or `[trivial]` marker, and none, read from the review text alone, describes a Major condition: the observation is a refactor (template data held as code), and its leads are packaging and test follow-ups to that refactor — no broken user-facing flow, no authorization gap, no data loss or unprotected data, and no absent ported behaviour.

## Status

- status: `post-user-review` — `pre-user-review` means this file was written right after the branch (code) review with no user review yet (`issue_cost_total` `0` → `100%`); `post-user-review` means it was re-written after user-review fixes, with the issues from the `<branch>_review*.md` files counted and weighted.
- last_updated: `2026-12-04`

## Notes

This is a deliberately basic but points-weighted estimate of the agentic-workflow success rate. The headline rate is `(story_points_total - issue_cost_total) / story_points_total`: the denominator is the sum of the story-plan tasks' story-point complexity estimates (the scope the agent committed to, weighted by effort rather than raw task count), and the subtraction is the severity-weighted cost of user-review observations (defects found after the workflow finished, each costing Minor `5` by default, Major `15` on an explicit marker or a documented broken-flow / security / data-integrity / missing-behaviour classification — with the deciding phrase quoted in the breakdown — and Trivial `2` only on an explicit marker). The retained raw counts (`story_plan_tasks`, `user_review_issues`) and per-issue costs under `## Counts breakdown` let the metric be refined later (e.g., richer per-issue severity triage) without losing the raw data. A unit closed via the unit loop's dispositioned outcome keeps its points in the denominator, so the rate counts them as delivered; here `dispositioned_points` is `0` and no dispositioned unit was matched. The commit range was read against `origin/dev` (`defaultBranch` = `dev`). The review's single substantive observation is followed by three un-indented "Leads" bullets; arm 2's grep counts every un-indented list item, so those leads count as observations of their own — read as one observation, `issue_cost_total` would be `5` and the rate `96.8%`.

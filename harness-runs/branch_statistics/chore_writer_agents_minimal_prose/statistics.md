# Branch statistics: chore_writer_agents_minimal_prose

## Summary

- `success_rate`: **`69.6%`** — headline metric.
- `story_points_total`: `115` — denominator (sum of every task's `_(points: <N>)_` story-point estimate in the story index's `## Phase 2 Readiness — Ordered Fix List`).
- `issue_cost_total`: `35` — subtraction (sum of each user-review observation's severity weight, in story-point units).
- `story_plan_tasks`: `9` — retained raw count of `## Phase 2 Readiness — Ordered Fix List` task entries.
- `user_review_issues`: `7` — retained raw count of observations across all `chore_writer_agents_minimal_prose_review*.md` user-review files.

Formula:

```
success_rate = round(clamp((story_points_total - issue_cost_total) / story_points_total, 0, 1) * 100, 1) percent
```

Worked example: `round(clamp((115 - 35) / 115, 0, 1) * 100, 1)` = `round(69.5652…, 1)` = `69.6%`.

Edge cases (the rate is always computed via the formula, then adjusted by these rules):

- **No issues** — when `issue_cost_total` is `0` (no user review yet, or a fully clean review) the rate is `100%`.
- **Clamped at zero** — when `issue_cost_total > story_points_total` (weighted defect load exceeds the planned story points), the raw value goes negative; the rate is **clamped to `0%`** rather than recorded as a negative number. The rate never exceeds `100%`.
- **No points** — when `story_points_total` is `0` the rate is recorded as `n/a` (cannot divide by zero). This is only reachable when the story index has **zero** task entries; a story index that has tasks but no `_(points: …)_` tags falls back to the legacy task-count denominator (see below), so it still produces a number.
- **No points tags (back-compat fallback)** — when the story index has task entries but **none** carry a `_(points: …)_` tag (an older branch predating story points), `story_points_total` falls back to `story_plan_tasks` (the legacy task-count denominator) and `## Notes` records that points were unavailable.

## Counts breakdown

Per-source raw numbers and per-issue costs are retained so the metric can be refined later without re-deriving them.

- **Story-index source** — `story_points_total`: `115`, `story_plan_tasks`: `9`
  - counted from `harness-runs/story_plans/chore_writer_agents_minimal_prose_story_plan.md` (the `N. [x] **Task K** — … _(layer: plugin)_ _(points: <N>)_` entries under its `## Phase 2 Readiness — Ordered Fix List`, counting `[ ]` and `[x]` alike; all nine are `[x]`). Section-scoped task-entry `grep -cE` → `9`.
  - per-task points (`_(points: <N>)_` tag on each entry), summed:
    - Task 1: `15`
    - Task 2: `15`
    - Task 3: `15`
    - Task 4: `10`
    - Task 5: `15`
    - Task 6: `10`
    - Task 7: `10`
    - Task 8: `15`
    - Task 9: `10`
    - **sum (`story_points_total`)**: `115` (section-scoped points `awk` → `115`)
  - `dispositioned_points`: `0` — no commit in `origin/dev..HEAD` (`git log --format='%h %s%n%b' origin/dev..HEAD`) carries the `record disposition of ` record, so no task here was closed without a fix and no unit token is listed.
  - Back-compat fallback did not fire: every entry carries a `_(points: …)_` tag.
- **User-review source** — `user_review_issues`: `7`, `issue_cost_total`: `35` (per user-review file, then summed)
  - Glob `harness-runs/user_reviews/chore_writer_agents_minimal_prose_review*.md` matched one file after dropping `_fix_plan` matches.
  - `harness-runs/user_reviews/chore_writer_agents_minimal_prose_review.md`: `7` observations → cost `35`. Counted by **arm 1, numbered headings** — `grep -cE '^#{2,4} +[0-9]+[.):]' <file>` → `7` (`## 1.` … `## 7.`); arm 2 is not evaluated or added, though the observations carry un-indented list items of their own. Each observation's assigned weight beside it:
    1. The `## Resolved values` lead-in sentences — "deliberately" is rationale and the placeholder list repeats the body → **Minor** `5`
    2. The `<repo_root>` / `<app_dir>` row — drop the declared-but-unused `<app_dir>` and read the `$(…)` sentence against the bar → **Minor** `5`
    3. The body of `## Unsolicited dispatch guidance` — example lists and the `Two things are not steering` paragraph, kept whole on a copy-based reason → **Minor** `5`
    4. The `<app_root>` row of `qa-tester.md` — rationale sentence and repeated `layers[].path` sentence → **Minor** `5`
    5. The `<docs_root>` / `<docs_retrieval>` rows — explanatory clauses instead of instructions → **Minor** `5`
    6. The rejected-findings paragraph — read the non-template parts against the bar in each variant → **Minor** `5`
    7. The inheritance paragraph in the mobile QA variants — describes a future implementation no reader acts on → **Minor** `5`
  - **total**: `7` observations → `issue_cost_total` `35`
  - Each file's observation count is the count of whatever top-level enumeration that file uses, taken from the first of four arms to return non-zero and never summed across arms: (1) numbered `##`–`####` headings with required trailing punctuation, `grep -cE '^#{2,4} +[0-9]+[.):]'` — here `7`, so arm 1 is this file's count; (2) top-level numbered/bulleted list items, `grep -cE '^[0-9]+\.|^[-*][[:space:]]'` — not evaluated; (3) an explicit per-observation marker the file itself uses, with the matching grep recorded beside the count; (4) `1`, reserved for a file with no enumeration of any kind. Every observation the user wrote is counted and weighted, including any a later fix plan verifies as OK.
  - Each observation is weighted in story-point units: **Major** `15` (explicit `[major]` marker, or the observation describes a broken/incorrect user-facing flow, a missing/client-only authorization gate, data loss/corruption/unprotected data, or an absent whole ported behaviour — the deciding phrase is quoted beside the observation), **Trivial** `2` (explicit `[trivial]` marker), **Minor** `5` (the default for every observation without a Major/Trivial classification).

**Why all seven here took the Minor default.** None carries an explicit `[major]` or `[trivial]` marker, and none, read from the review text alone, describes a Major condition: each asks for prose to be cut or reworded against the minimal-prose bar (rationale, repeated statements, explanatory clauses), with behaviour unchanged — no broken user-facing flow, no authorization gap, no data loss and no absent ported behaviour.

## Status

- status: `post-user-review` — `pre-user-review` means this file was written right after the branch (code) review with no user review yet (`issue_cost_total` `0` → `100%`); `post-user-review` means it was re-written after user-review fixes, with the issues from the `chore_writer_agents_minimal_prose_review*.md` files counted and weighted.
- last_updated: `2026-12-17`

## Notes

This is a deliberately basic but points-weighted estimate of the agentic-workflow success rate. The headline rate is `(story_points_total - issue_cost_total) / story_points_total`: the denominator is the sum of the story-plan tasks' story-point complexity estimates (the scope the agent committed to, weighted by effort rather than raw task count), and the subtraction is the severity-weighted cost of user-review observations (defects found after the workflow finished, each costing Minor `5` by default, Major `15` on an explicit marker or a documented broken-flow / security / data-integrity / missing-behaviour classification — with the deciding phrase quoted in the breakdown — and Trivial `2` only on an explicit marker). The retained raw counts (`story_plan_tasks`, `user_review_issues`) and per-issue costs under `## Counts breakdown` let the metric be refined later (e.g., richer per-issue severity triage) without losing the raw data. A unit closed via the unit loop's dispositioned outcome keeps its points in the denominator, so the rate counts them as delivered; on this branch no unit was dispositioned.

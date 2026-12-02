# Branch statistics: feat_commit_push_tick

## Summary

- `success_rate`: **`76.6%`** — headline metric.
- `story_points_total`: `235` — denominator (sum of every task's `_(points: <N>)_` story-point estimate in the story index's `## Phase 2 Readiness — Ordered Fix List`).
- `issue_cost_total`: `55` — subtraction (sum of each user-review observation's severity weight, in story-point units).
- `story_plan_tasks`: `15` — retained raw count of `## Phase 2 Readiness — Ordered Fix List` task entries.
- `user_review_issues`: `5` — retained raw count of observations across all `feat_commit_push_tick_review*.md` user-review files.

Formula:

```
success_rate = round(clamp((story_points_total - issue_cost_total) / story_points_total, 0, 1) * 100, 1) percent
```

Worked example: `round(clamp((235 - 55) / 235, 0, 1) * 100, 1)` = `round(76.5957…, 1)` = `76.6%`.

Edge cases (the rate is always computed via the formula, then adjusted by these rules):

- **No issues** — when `issue_cost_total` is `0` (no user review yet, or a fully clean review) the rate is `100%`.
- **Clamped at zero** — when `issue_cost_total > story_points_total` (weighted defect load exceeds the planned story points), the raw value goes negative; the rate is **clamped to `0%`** rather than recorded as a negative number. The rate never exceeds `100%`.
- **No points** — when `story_points_total` is `0` the rate is recorded as `n/a` (cannot divide by zero). This is only reachable when the story index has **zero** task entries; a story index that has tasks but no `_(points: …)_` tags falls back to the legacy task-count denominator (see below), so it still produces a number.
- **No points tags (back-compat fallback)** — when the story index has task entries but **none** carry a `_(points: …)_` tag (an older branch predating story points), `story_points_total` falls back to `story_plan_tasks` (the legacy task-count denominator) and `## Notes` records that points were unavailable.

## Counts breakdown

Per-source raw numbers and per-issue costs are retained so the metric can be refined later without re-deriving them.

- **Story-index source** — `story_points_total`: `235`, `story_plan_tasks`: `15`
  - counted from `harness-runs/story_plans/feat_commit_push_tick_story_plan.md` (the `N. [x] **Task K** — … _(layer: …)_ _(points: <N>)_` entries under its `## Phase 2 Readiness — Ordered Fix List`, counting `[ ]` and `[x]` alike; all 15 are `[x]`). Raw count: section-scoped `awk` piped to `grep -cE '^[0-9]+\.\s*\[[ x]\]\s*\*\*Task'` → `15`. Sum: section-scoped `awk` piped to `grep -oE '_\(points: *[0-9]+\)_' | grep -oE '[0-9]+' | awk '{s+=$1} END{print s+0}'` → `235`.
  - per-task points (`_(points: <N>)_` tag on each entry), summed:
    - Task 1: `20`
    - Task 2: `15`
    - Task 3: `20`
    - Task 4: `10`
    - Task 5: `10`
    - Task 6: `10`
    - Task 7: `15`
    - Task 8: `20`
    - Task 9: `20`
    - Task 10: `15`
    - Task 11: `20`
    - Task 12: `15`
    - Task 13: `20`
    - Task 14: `10`
    - Task 15: `15`
    - **sum (`story_points_total`)**: `235`
  - `dispositioned_points`: `0` — no commit in `origin/dev..HEAD` (from `git log --format='%h %s%n%b' origin/dev..HEAD`) carries the `record disposition of ` record, so no task here was closed without a fix, and no unpointed unit token was matched.
  - (Back-compat: every entry carries a `_(points: …)_` tag, so the fallback to `story_plan_tasks` = `15` did not fire.)
- **User-review source** — `user_review_issues`: `5`, `issue_cost_total`: `55` (per user-review file, then summed)
  - Glob `harness-runs/user_reviews/feat_commit_push_tick_review*.md`, after dropping any match containing `_fix_plan`: two files, `feat_commit_push_tick_review.md` and `feat_commit_push_tick_review_2.md`.
  - `harness-runs/user_reviews/feat_commit_push_tick_review.md`: `4` observations → cost `40`. Counted by **arm 2, top-level list items**: `grep -cE '^[0-9]+\.|^[-*][[:space:]]' <file>` → `4`, arm 1 (`grep -cE '^#{2,4} +[0-9]+[.):]' <file>`) having returned `0`. Each observation's assigned weight beside it:
    1. a function-node park saved after P3 is ticked is dropped by `decide_planning_entry`'s early `PlanningDone` → **Major** `15` — deciding phrase: *"A park saved after P3 is ticked is never resumed"*, *"the commits stay unpushed with no park left. A `landed_wrong` park at `commit_task_plan` is lost the same way"* (the resume flow works incorrectly end-to-end).
    2. a commit-wrapper call killed between the tick and the commit leaves the ledger tick uncommitted (no `INT` / `TERM` / `HUP` trap) → **Major** `15` — deciding phrase: *"answers planning done with the task plan never committed: the \"ledger ticked, work not committed\" state the decided rule forbids"* (ledger state corrupted relative to the committed work).
    3. check 14 `function-park-resumes` cannot catch a park rebound to a stop → **Minor** `5` (a static-check coverage gap; no flow is broken by it).
    4. a `refused` push's `<ask>` park cannot be resumed as its text says (marked "Best effort") → **Minor** `5` (the review itself notes the guard's refusal record still fails the run: "the park only misleads").
  - `harness-runs/user_reviews/feat_commit_push_tick_review_2.md`: `1` observation → cost `15`. Counted by **arm 2, top-level list items**: `grep -cE '^[0-9]+\.|^[-*][[:space:]]' <file>` → `1`, arm 1 (`grep -cE '^#{2,4} +[0-9]+[.):]' <file>`) having returned `0`; the observation's un-numbered prose paragraphs ("The issue.", "The correct behaviour.", "Proposed solution …") are parts of that one item, not separate observations. Its assigned weight:
    1. an unanswered function-node park after P3 is re-run without its answer → **Major** `15` — deciding phrase: *"re-runs the parked call as if answered"*, *"the node most likely reads `committed` and the walk goes on, skipping the human look at `commit_sha:` the park exists to force"* (the park-and-resume flow works incorrectly end-to-end).
  - **total**: `5` observations → `issue_cost_total` `55`
  - Each file's observation count is the count of whatever top-level enumeration that file uses, taken from the first of four arms to return non-zero and never summed across arms: (1) numbered `##`–`####` headings with required trailing punctuation, `grep -cE '^#{2,4} +[0-9]+[.):]'` — here `0` for both files; (2) top-level numbered/bulleted list items, `grep -cE '^[0-9]+\.|^[-*][[:space:]]'` — here `4` and `1`, so arm 2 is each file's count; (3) an explicit per-observation marker the file itself uses, with the matching grep recorded beside the count; (4) `1`, reserved for a file with no enumeration of any kind. Every observation the user wrote is counted and weighted, including any a later fix plan verifies as OK — the count measures what the user found, not what survived triage.
  - Each observation is weighted in story-point units: **Major** `15` (explicit `[major]` marker, or the observation describes a broken/incorrect user-facing flow, a missing/client-only authorization gate, data loss/corruption/unprotected data, or an absent whole ported behaviour — the deciding phrase is quoted beside the observation), **Trivial** `2` (explicit `[trivial]` marker), **Minor** `5` (the default for every observation without a Major/Trivial classification).

## Status

- status: `post-user-review` — `pre-user-review` means this file was written right after the branch (code) review with no user review yet (`issue_cost_total` `0` → `100%`); `post-user-review` means it was re-written after user-review fixes, with the issues from the `feat_commit_push_tick_review*.md` files counted and weighted.
- last_updated: `2026-12-02`

## Notes

This is a deliberately basic but points-weighted estimate of the agentic-workflow success rate. The headline rate is `(story_points_total - issue_cost_total) / story_points_total`: the denominator is the sum of the story-plan tasks' story-point complexity estimates (the scope the agent committed to, weighted by effort rather than raw task count), and the subtraction is the severity-weighted cost of user-review observations (defects found after the workflow finished, each costing Minor `5` by default, Major `15` on an explicit marker or a documented broken-flow / security / data-integrity / missing-behaviour classification — with the deciding phrase quoted in the breakdown — and Trivial `2` only on an explicit marker). The retained raw counts (`story_plan_tasks`, `user_review_issues`) and per-issue costs under `## Counts breakdown` let the metric be refined later (e.g., richer per-issue severity triage) without losing the raw data. A unit closed via the unit loop's dispositioned outcome keeps its points in the denominator, so the rate counts them as delivered; here `dispositioned_points` is `0` and no dispositioned unit was matched.

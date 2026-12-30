### 7. The round command still uses `<n+1>` after its `<n>` was removed

**File:** `plugin/commands/branch-start-user-review-fix-autonomous.md` (`## Hard boundary`) — "their feedback arrives as the next round's"

The branch removed the definition of `<n>` from `## Resolved values`, which now names `<branch>` as the one ordinary path placeholder. `## Hard boundary` still spells the next review file as `<branch>_review_<n+1>.md`, so the file uses a placeholder it no longer resolves.

**Fix:** in that sentence, change

```
their feedback arrives as the next round's `<state_dir>/user_reviews/<branch>_review_<n+1>.md` drop.
```

to

```
their feedback arrives as the next round's review file under `<state_dir>/user_reviews/`.
```

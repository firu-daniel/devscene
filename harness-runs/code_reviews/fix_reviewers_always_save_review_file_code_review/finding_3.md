### 3. The flow host's README does not list the new `committed_files` reader

**File:** `devscene-flow-host/README.md` (`## The layers` → the `records` table row, and the `records` bullet that describes each reader) — "`is_tracked` and `committed_text` (`records/git_tracked.py`)"

This branch adds a public reader, `committed_files`, to `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`. `host/stale_review.py` → `clear_stale_review` uses it to decide whether `HEAD` holds a review's index or findings folder. The README names every reader of the `records` layer in two places, and both still list only `is_tracked` and `committed_text` for that module:

- the `records` row of the layer table: "`is_tracked` and `committed_text` (`records/git_tracked.py`), `pending_review_answers`, …";
- the `records` bullet: "`is_tracked` and `committed_text` (`records/git_tracked.py`) read whether git tracks a path, through `git ls-files`, and what it holds at `HEAD`, through `git show`, `None` when `HEAD` has no such path".

The branch updated the same README's `host` row and `host` bullet for this change, so the `records` half was left behind.

This is a Should Fix: the text only describes the package, and no step fails.

**Fix:** two edits in `devscene-flow-host/README.md`.

1. In the `records` table row, replace

   ```
   `is_tracked` and `committed_text` (`records/git_tracked.py`), `pending_review_answers`
   ```

   with

   ```
   `is_tracked`, `committed_text` and `committed_files` (`records/git_tracked.py`), `pending_review_answers`
   ```

2. In the `records` bullet, replace

   ```
   `is_tracked` and `committed_text` (`records/git_tracked.py`) read whether git tracks a path, through `git ls-files`, and what it holds at `HEAD`, through `git show`, `None` when `HEAD` has no such path;
   ```

   with

   ```
   `is_tracked`, `committed_text` and `committed_files` (`records/git_tracked.py`) read whether git tracks a path, through `git ls-files`, what it holds at `HEAD`, through `git show`, `None` when `HEAD` has no such path, and every file `HEAD` holds at or under it, through `git ls-tree`;
   ```

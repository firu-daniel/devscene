# Review plan meta-review — iteration 0

## Should Fix
1. **Finding 3's site list misses one comment that carries the same stale wording** — refers to review finding #3. File: `harness-runs/code_reviews/fix_driver_unpushed_commits_code_review/finding_3.md`.
   The finding limits the edit to "the five sites below". The header comment above `classify_run_exit` in `cli/templates/scripts/autonomous-watcher.sh`, in the paragraph opening "Consume-then-archive contract", says the same thing and is not listed: "less the escalations a driver park held for their unit (hold_driver_held)". Step 4 of the fix quotes only the two comments inside the function body. An implementer who follows the finding leaves this comment describing `held:` as escalations only. It is a code comment, so no step fails.
   Confirmed by reading the watcher; nothing was executed.
   **Fix:** in `finding_3.md`, add this comment to step 4, reworded to "less the pairs a driver park held for a later drive (hold_driver_held)", and correct the count of sites in the `**File:**` line.

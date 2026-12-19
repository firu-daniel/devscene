### 3. One ref race permanently skips a document that was written and reviewed

**File:** `plugin/instructions/docs_phase_instructions.md` (`## Loop` step 2, the **Commit + push** bullet) — "Where the call committed nothing, for any reason but exit 3"

The document commit uses the wrapper's plain form. When the branch moves under the wrapper or its ref cannot be locked, that form commits nothing and exits 1 (`cli/templates/scripts/commit-on-branch.sh` → "lock_exit=1"). The `--artifact` form exits 4 for the same cause, and `## Loop` step 1 issues that call once more. The **Commit + push** bullet has no second attempt: it marks the entry `[-]` at once, and a `[-]` entry is never tried again. A passing race therefore drops a finished document from the branch for good.

This was confirmed by reading the wrapper, not by forcing a lock.

**Fix:** allow one repeat of the identical call before closing the target. Replace the bullet's last sentence with:

```markdown
Where the call committed nothing, for any reason but exit 3, issue the identical commit call once more. Where that call also commits nothing, for any reason but exit 3, change the entry to `[-]` with the cause `commit refused — <error line>`, commit with `<commit_call> --artifact docs-targets`, log a refused commit, and go on.
```

`### Entering the phase` step 1 and step 3's `written` bullet already route through this bullet, so they need no edit.

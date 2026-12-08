### 2. **Check 14.** in the flow host README says "the four commit functions" but lists seven

**File:** `devscene-flow-host/README.md` (the paragraph opening "**Check 14.**") — "requires a node running one of the four commit functions,"

This branch added `commit_questions` and `flip_meta_entry` to the list, so it now names seven functions: `commit_ledger`, `commit_entry`, `flip_row_entry`, `commit_review`, `flip_review_entry`, `commit_questions` and `flip_meta_entry`. The count still says "four". It was already wrong before this branch, at five functions, and the branch's edit of the same sentence left it in place. The check this paragraph describes, `devscene-flow-host/tests/core_agreement.py` → `function-park-resumes`, keys on the function names and not on a count. A reader who counts the list against the sentence gets two different answers.

**Fix:** in that sentence, replace

```
one of the four commit functions, `commit_ledger`,
```

with

```
one of the commit functions `commit_ledger`,
```

so the sentence carries no count that the next added function would make stale. The change is prose only, so the fix runs no test.

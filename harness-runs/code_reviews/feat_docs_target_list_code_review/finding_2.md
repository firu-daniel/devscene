### 2. The phase's own documents defeat the nothing-to-survey test in a later round

**File:** `plugin/instructions/docs_phase_instructions.md` (`## What to survey`) — "holds **only** non-product paths"

A section records as `surveyed` the commit that was `HEAD` before its survey, so the documents that phase then commits come after it. The next user-review round's range starts at that commit and therefore contains those `docs: ` commits. `<docs_root>/` is not in the list of non-product paths, so the name list is never "only non-product" once an earlier phase has written a document. A round that changed no product code then dispatches a survey over the harness's own documents instead of recording `no product-code changes`.

A probe ran the since-last-survey name command over a throwaway repository whose only commits after `<base>` were the target list, one document under `docs/features/` and a user-review file. It printed `docs/features/a.md`.

**Fix:** add `<docs_root>/` to the list in the **Nothing to survey.** paragraph:

```markdown
When the name list is empty or holds **only** non-product paths — `<state_dir>/`, `<docs_root>/`, `.claude/`, `<scripts_dir>/`, `*.test.*`, CI/config, lockfiles — write this run's section
```

Leave the rest of the paragraph and the four `git` commands as they are.

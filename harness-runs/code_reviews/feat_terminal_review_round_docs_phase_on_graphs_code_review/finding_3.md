### 3. `docs/cli.md` promises a note for a document that still fails its review, and none is printed

**File:** `docs/cli.md` (§5, **A user-review round typed in a terminal**, the bullet **What does not stop the documentation phase.**) — "The session tells you about each in a note."

The bullet this branch adds says that the session tells the user in a note about everything in the list of the same name under **A task run typed in a terminal**. That list includes a document that still fails its review after three revisions. The flow host prints no such note:

- `devscene-flow-host/src/devscene_flow_host/host/docs_documents_dispatch.py` (`_reviewed`) records a failed review and narrates nothing.
- `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py` (`save`) then appends the entry to `needs_review.md` and prints only the ordinary `D: docs target <slug> committed: …` line.

So the user is not told, and only `needs_review.md` records it. This is a Should Fix because the sentence describes the tool and no step fails by it. A new note is not the fix: the same code runs in a headless round, whose behaviour this branch must not change.

Confirmed by reading the code; no run was made.

**Fix:** in that bullet, replace the last sentence, "The session tells you about each in a note.", with:

```markdown
The session tells you about each in a note, except for a document that still fails its review after three revisions: it is committed as it is, and only `<stateDir>/docs_catalog/needs_review.md` names it, so look there once the round is over.
```

Change nothing in the task run's own list.

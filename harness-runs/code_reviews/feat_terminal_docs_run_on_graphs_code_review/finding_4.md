### 4. The flow host's README says a failed writer's document is not put back, but it is

**File:** `devscene-flow-host/README.md` (`## What it reads, answers and keeps`, the bullet **The user's other changes**) — "is not put back when that writer fails"

The sentence reads: "A document that was already uncommitted when the writer was handed out is not put back when that writer fails." When a writer fails, `host/catalog_commits.py` → `leave` puts the entry's document back with no such exception. What is protected is a different document: one an answer names in place of the entry's own. `host/docs_documents_dispatch.py` → `_put_back_named` leaves that one alone when `TerminalRecord.users_paths` lists it. This was confirmed by reading those two functions; no probe was run for it.

**Fix:** replace the sentence with:

```
A document of the docs tree that an answer names in place of the entry's own is not put back when it was already uncommitted at the hand-out.
```

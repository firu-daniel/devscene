### 2. `docs/remote-execution.md` → **The terminal route.** hands the adopter `/devscene:branch-qa-test <branch>` inline, in a line this branch rewrote

**File:** `docs/remote-execution.md` (`### The interactive-test phase` → the paragraph opening `**The terminal route.**`) — "Run `/devscene:branch-qa-test <branch>` before merging, from a terminal session,"

This branch rewrote this paragraph. It renamed **The local route.** to **The terminal route.** and added "from a terminal session". The paragraph still gives the one command an adopter must run before merging inline, inside a sentence. The lessons ledger (`harness-runs/lessons.md` → `## Adopter-facing documentation`) says: *"Every command an adopter is meant to run sits in a fenced block, one command per line; never inline it, join two with prose, or cut its block when compacting a document."* This branch's other new adopter-facing routes to the same command follow that rule: `README.md`'s sandbox bullet and `docs/watcher.md` → `## 6. What a human must do, and what ships unexercised` each put `/devscene:branch-qa-test <branch>` in a fenced block. This page, which both of them cite (`docs/watcher.md` links `### The interactive-test phase`), is the one that does not.

The inline form predates this branch. The branch edited the line and left it in place. It is graded Should Fix because no step fails: the inline command is still correct when run. The failure sentence cannot be completed with a checkable wrong result.

**Fix:** replace the paragraph with:

````markdown
**The terminal route.** Before merging, from a terminal session, either in the mirror after `remote-run.sh sync` or in any checkout of the pushed branch, run:

```
/devscene:branch-qa-test <branch>
```
````

Keep the blank line before and after the fenced block. Edit nothing else in the section.

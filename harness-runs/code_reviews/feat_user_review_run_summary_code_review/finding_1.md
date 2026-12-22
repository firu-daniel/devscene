### 1. The tree-state precondition explains the summary exemption instead of instructing it

**File:** `plugin/commands/branch-start-user-review-fix-autonomous.md` → step 5, **Tree-state precondition.** — "a session stopped before its commit left it"
**Class:** Broken contract
**Failure:** If the engine session loads `branch-start-user-review-fix-autonomous.md`, then it reads "a session stopped before its commit left it", which changes nothing it does.

The branch adds this sentence to step 5:

> Do not halt on a modified `<state_dir>/run_summaries/<branch>.md` while the active round's ledger has `R5c` resolved and `R5` `[ ]`: a session stopped before its commit left it, and step 7's Override M commits it.

The condition and the instruction not to halt are needed. The clause after the colon says how the file came to be modified, which is rationale. The one fact the session acts on, that it must leave the file for Override M to commit, is stated only as a description. `.claude/context/plugin.md` → `## Writing agent prose` requires a direct instruction and drops rationale the agent does not act on.

**Fix:** replace that one sentence with:

```
Do not halt on a modified `<state_dir>/run_summaries/<branch>.md` while the active round's ledger has `R5c` resolved and `R5` `[ ]`; leave it for step 7's Override M to commit.
```

Change nothing else in step 5. The decision's reason is already recorded in `docs/flow-graph-walker.md` → `### A user-review round's section of the run summary`.

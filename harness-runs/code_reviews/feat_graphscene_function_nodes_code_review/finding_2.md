### 2. `run_loop.py` still offers "the harness's round and ledger hooks" as its example, but the harness no longer has any hooks

**File:** `graphscene/src/graphscene/engine/run_loop.py` (module docstring, *"Deliberately not covered"*) — "as the harness's round and ledger hooks are."

The run loop's docstring explains that it never re-runs a dispatch after-hook lost to a crash. As its example, it says a host makes such a hook re-derivable "from what `current` returns, as the harness's round and ledger hooks are." This branch retired those hooks. `PlanningHooks` is deleted, the shipped planning graph declares no `vocabulary.hooks`, and the round commit and the ledger flips are now function nodes run through `PlanningFunctions`. The example now points at something that no longer exists.

The sentence also names the harness inside the generic library. `.claude/context/graphscene.md` → `## What this layer owns, and what it is not` says the layer "owns the generic library and nothing harness-specific". This is a stale code comment, so it is graded Should Fix.

**Fix:** in the module docstring of `graphscene/src/graphscene/engine/run_loop.py`, replace these lines:

```
- Re-running a dispatch after-hook lost to a crash after its record was saved: a host that must
  not lose one makes it re-derivable from what `current` returns, as the harness's round and
  ledger hooks are.
```

with these lines:

```
- Re-running a dispatch after-hook lost to a crash after its record was saved: a host that must
  not lose one makes it re-derivable from what `current` returns.
```

No test file changes, so this fix runs no test.

### 2. `branch-user-review.md` gains a rationale clause its reader does not act on

**File:** `plugin/commands/branch-user-review.md`, step 2 (**Which-branch resolution.**) — "because the watcher rejects a file dropped for it"
**Class:** Broken contract
**Failure:** If the session running `/devscene:branch-user-review` loads `branch-user-review.md`, then it reads "because the watcher rejects a file dropped for it", which changes nothing it does.

The sentence already gives the whole instruction for a refused launch: print the field, point at `/devscene:branch-resume <branch>` and stop. The added clause only argues for that instruction. `.claude/context/plugin.md` → `## Writing agent prose` says to drop rationale the agent does not act on.

**Fix:** in step 2, replace

```
print that field, point at `/devscene:branch-resume <branch>` and stop, because the watcher rejects a file dropped for it.
```

with

```
print that field, point at `/devscene:branch-resume <branch>` and stop.
```

Change nothing else in the step.

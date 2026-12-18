### 5. The digest's write step lost the code span around its directory command

**File:** `plugin/instructions/clarification_digest_instructions.md` (`## Where it is written`) — "Create the directory first with a plain mkdir -p if it is absent."

The sentence this one replaced wrote the command as `` `mkdir -p` ``, as every other mention of it under `plugin/instructions/` does. The rewrite dropped the backticks, so the command reads as prose.

**Fix:** replace

```
Create the directory first with a plain mkdir -p if it is absent.
```

with

```
Create the directory first with a plain `mkdir -p` if it is absent.
```

This sentence is the digest's own. `improvement_observations_instructions.md` and `dispatch_discipline_instructions.md` carry the rest of the **Write mechanics** paragraph without it, so no other copy changes.

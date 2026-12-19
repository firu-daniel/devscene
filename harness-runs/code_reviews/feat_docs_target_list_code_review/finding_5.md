### 5. The binding registry omits the docs phase, which now uses `<commit_call>`

**File:** `docs/instruction-files.md` (`### Files that declare bindings`) — "It declares `<escalate>`, `<per_unit_review>` and `<commit_call>` itself."

`plugin/instructions/docs_phase_instructions.md` now takes `<commit_call>` from the calling fork (its `## Resolved values`: "`<commit_call>` is the calling fork's binding"). `.claude/context/plugin.md` → `## Registries — a name routed to an implementation` makes this list the one place that tracks such files, and the new user is not in it. Both forks that run the phase bind the value, so no run fails today, which is why this is a Should Fix. The same gap was recorded as a Should Fix in the plan's architecture review and not taken up.

**Fix:** add one bullet after the `unit_loop_core.md` bullet:

```markdown
- `plugin/instructions/docs_phase_instructions.md` — the docs phase that families 1 and 3 run from their autonomous forks. It has no binding table and uses `<commit_call>` as the calling fork binds it.
```

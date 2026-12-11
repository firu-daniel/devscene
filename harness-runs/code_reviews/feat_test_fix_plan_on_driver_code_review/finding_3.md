### 3. `AUTONOMOUS_FLOW.md`'s Run gates row lists two of the driver's four hand-offs at `G`

**File:** `plugin/docs/AUTONOMOUS_FLOW.md` (the `Run gates phase — the Run gates wrapper, the fix-plan writer and its approving reviewer` row) — "handing the engine session off at `G` once a committed test fix plan has open entries, or on `in-session`"

The row now says the driver hands the engine session off at `G` only on a committed plan with open entries or on `in-session`. The core's driver paragraph, which this row cites, names two more hand-offs. One is a `fail` at `MAX_GATE_ROUNDS`, where the engine session's G.1 escalates. The other is G.0's `fix` arm (`plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates`, the paragraph opening *"On the opt-in script-driven planning path"*). `docs/config.md` §5 and `docs/watcher.md` both list all four. A maintainer reading this flow document to learn when the engine session runs Phase G would conclude that a capped round, or a resume onto an in-flight plan, stays on the driver. It does not. Nothing here is executed, so this is a Should Fix.

**Fix:** replace the clause quoted above with:

```
handing the engine session off at `G` once a committed test fix plan has open entries, on G.0's `fix` arm, on a `fail` at `MAX_GATE_ROUNDS` and on `in-session`
```

This is a prose-only change, so no test runs for it.

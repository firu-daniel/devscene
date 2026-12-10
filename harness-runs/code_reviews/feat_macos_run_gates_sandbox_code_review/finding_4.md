### 4. The launcher's `OUTER_LOOP_SCRIPTS` row comment still says it runs "on a bubblewrap host"

**File:** `cli/src/generators/outerLoopScripts.ts` (`OUTER_LOOP_SCRIPTS`, the comment above the `launch-sandboxed-gates.sh` row) — "Run by the orchestrating session's Phase G on a bubblewrap host"

Since this branch, both callers issue the launcher on every host, and on macOS it starts the round under its own Seatbelt profile. The callers are the orchestrating session's G.1, through `<gate_launcher>`, and the run driver's Run gates row (`devscene-flow-host/src/devscene_flow_host/host/gate_round.py`). The comment's host qualifier is stale, and it leaves out the driver. It is a code comment, so it is never a Must Fix, and it gives no step. It is graded Nice to Have.

**Fix:** replace the two-line comment above the `launch-sandboxed-gates.sh` row with:

```ts
  // Run by the orchestrating session's Phase G and by the run driver's Run gates row, on every host;
  // no `DENY_SCRIPT_BASENAMES` entry, because it must be reachable.
```

Change nothing in the row itself. The fix edits no test file, so it runs no test of its own.

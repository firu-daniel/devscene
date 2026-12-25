### 1. The gate launcher's row in the shipped-script table still names a session as its caller

**Site:** `cli/src/generators/outerLoopScripts.ts` → `OUTER_LOOP_SCRIPTS`, the comment above the `launch-sandboxed-gates.sh` row, *"Run by the orchestrating session's Phase G and by the run driver's Run gates row, on every host"*; and the doc comment on `agentInvocable` in the same file, *"exactly when a \*dispatched agent\* or \*the orchestrating session\* is the thing that runs the file"*.

**Rule:** `.claude/context/conventions.md` → `## What accompanies a new unit of each kind`, row *An outer-loop script*: its row in the shipped table has `agentInvocable` *"set deliberately"*.

**Problem.** This branch removes the `<gate_launcher>` binding, so no session issues `launch-sandboxed-gates.sh` any more. Only the run driver does (`devscene-flow-host/src/devscene_flow_host/host/gate_round.py`). The branch corrected this in the script's own header (*"Used by: the run driver's Run gates rows alone"*) and in `plugin/docs/AUTONOMOUS_FLOW.md` (*"an excluded row of the shipped table that only the run driver issues"*). It did not correct the table that decides the permission profile:

- The row's comment names a caller that no longer exists.
- The row's `agentInvocable: true` contradicts the flag's own definition, which says `true` exactly when an agent or the orchestrating session runs the script. The table gives no reason for the exception, so the value no longer reads as set deliberately.

The value itself is right for this branch. The task prompt requires that *"The sessions the driver starts get the same permission profile, flags, directories and environment as today"*, and changing the flag would remove the script's allow entries from that profile.

This is a Should Fix: both sites are code comments, and no behaviour is wrong.

**Fix.** Edit comments only, in `cli/src/generators/outerLoopScripts.ts`. Leave `agentInvocable: true` and `runsUnsandboxed: true` on the row as they are.

1. Replace the comment above the `launch-sandboxed-gates.sh` row. It must say that the run driver's Run gates rows alone run the script, that no session's instructions issue it, and that `agentInvocable` stays `true` so the generated permission profile does not change. Keep the statement that it carries no `DENY_SCRIPT_BASENAMES` entry, without the reason *"because it must be reachable"*, which referred to the session.
2. In the doc comment on `agentInvocable`, name the gate launcher as the one exception to *"exactly when"*, and point at the row's comment for the reason.

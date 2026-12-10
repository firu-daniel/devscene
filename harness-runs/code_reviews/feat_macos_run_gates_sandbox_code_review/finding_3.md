### 3. G.1's no-stdout-line case gives a reason that is now false on macOS

**File:** `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates`, step 2, the bullet opening "**No stdout line**" — "do not issue the run form: on a host where the launcher refuses, the run form's worker dies with its call"

The instruction itself still holds: on a refusal, take the no-verdict-line case and do not issue the run form. The reason after the colon was true only while every launcher refusal came from a bubblewrap host, where a detached worker does not outlive its call (`docs/sandbox-verification.md` §5 F10). This branch adds refusals on other hosts. A macOS host refuses when `sandbox-exec` is not on `PATH` or its preflight fails, and WSL1 or any unsupported host refuses with *"this host has neither bubblewrap nor Seatbelt"* (`cli/templates/scripts/launch-sandboxed-gates.sh` → THE CHECKS, checks 5, 11 and 12). On macOS the run form's worker does outlive its call, since `fix_gate_worker_sandbox_start` (`docs/sandbox-verification.md` §5 F17). The reason now given is therefore false there. The real ground is the branch's standing rule: gates never fall back to a run the launcher declined (`docs/cli.md` §6 → **What a host needs.**, *"Each refusal is the round's end"*).

The action is unchanged, so this is a Should Fix. The text is a rationale clause the engine session does not act on, and it has become false. `.claude/context/plugin.md` → `## Writing agent prose` asks for rationale the agent does not act on to be dropped, not reworded. `grep -rn "dies with its call"` finds this one site and no citer.

**Fix:** delete the clause after the colon, and the colon with it, so the bullet reads:

```
   - **No stdout line** — the launcher refused with one stderr line. Take the no-verdict-line case below, and do not issue the run form.
```

Change nothing else in the section. The fix adds no words and edits no test file, so it runs no test of its own.

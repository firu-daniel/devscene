### 5. The sandbox record cites G.1 for a launcher refusal that G.1 no longer handles

**File:** `docs/sandbox-record.md` (residual 13, **Where it cannot run.**) — "is a refusal, and Phase G escalates it, so an unattended run parks with the launcher's reason"

The paragraph says twice that Phase G escalates a launcher refusal, and the first time cites `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates`. This branch removed the launcher from G.1, so the cited section says nothing about it. The run driver alone issues the launcher and parks the run on a refusal. `docs/cli.md` → **What a host needs.** was corrected for the same fact ("driver parks the run"). This document describes the current state, unlike the dated rows of `docs/sandbox-verification.md`, which keep their text. Confirmed by reading.

**Fix:** in that paragraph,

- replace "is a refusal, and Phase G escalates it, so an unattended run parks with the launcher's reason (`plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates`)." with "is a refusal, and the run driver, which alone issues the launcher, parks the run with the launcher's reason (`devscene-flow-host/src/devscene_flow_host/host/gate_round.py` → `run_gate_round`)."
- replace "is a refusal, and Phase G escalates it, so an unattended run parks (derived from the code:" with "is a refusal, and the run driver parks the run (derived from the code:"

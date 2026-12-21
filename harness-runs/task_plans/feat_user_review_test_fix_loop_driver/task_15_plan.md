### Task 15 — Say in the plugin's flow document that the driver makes a round's test fixes

**Goal:** Have the plugin's flow document say that, on the opt-in script-driven path, the run driver makes and reviews a round's test fixes and runs the next gate round. It should also say where the engine session still takes over: after `RG`, at the round's closing steps, and at `RG` only when the gate launcher cannot run the gates sandboxed.

**Depends on:** Task 9, which makes the driver do what this text states. The text ships after it, so the engine session is never told to skip work the driver does not yet do.

**Where this layer stops.** This document's one row. No agent, command or instruction file changes. `plugin/commands/branch-start-user-review-fix-autonomous.md` already runs Phase G from G.0 when `RG` is `[ ]`. `plugin/instructions/autonomous_pause_and_ledger.md` §1.4 already says `RG` is `[x]` after a pass in the driver's drive and otherwise `[ ]` for the session's Phase G. Both stay true.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] The **Unattended hands-on-review entry point** row, the clause on `flows/user_review_run_gates.graph.json`, says the graph runs the round's Run gates. Where they fail, it has the round's test fix plan written, reviewed and committed, then has each of its fixes implemented, reviewed layer by layer and committed with its review files before the next gate round, ticking `RG` when the gates pass. The closing clause says the engine session then starts at the first open entry of the ledger's `## Fixing` section: after the Run gates, or at `RG`, running the round's Run gates from G.0, when the gate launcher answered `in-session`. Drop "making and reviewing the open test fixes".

**Verification:**

- `grep -n "making and reviewing the open test fixes" plugin/docs/AUTONOMOUS_FLOW.md` finds nothing.
- `grep -n "in-session" plugin/docs/AUTONOMOUS_FLOW.md` shows the row naming the one hand-off left at `RG`.

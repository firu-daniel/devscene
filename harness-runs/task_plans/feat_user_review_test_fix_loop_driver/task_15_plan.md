### Task 15 — Say in the plugin's flow document that the driver makes a round's test fixes, and roll up their assumptions

**Goal:** Have the plugin's flow document say that, on the opt-in script-driven path, the run driver makes and reviews a round's test fixes and runs the next gate round. It should also say where the engine session still takes over: after `RG`, at the round's closing steps, and at `RG` only when the gate launcher cannot run the gates sandboxed. Have the round's autonomous fork roll up the assumptions those driven test fixes recorded in its Done summary.

**Depends on:** Task 9, which makes the driver do what this text states. The text ships after it, so the engine session is never told to skip work the driver does not yet do, or to read assumptions from files no fix has written.

**Where this layer stops.** This document's one row and the fork's one Done-summary sentence. `plugin/commands/branch-start-user-review-fix-autonomous.md` already runs Phase G from G.0 when `RG` is `[ ]`. `plugin/instructions/autonomous_pause_and_ledger.md` §1.4 already says `RG` is `[x]` after a pass in the driver's drive and otherwise `[ ]` for the session's Phase G. Both stay true. In `plugin/instructions/user_review_fixes_instructions_autonomous.md`, **On resume** and the Done summary's counts by `<gate_key>` stay as written: a pair raised by `user_review_run_gates` is still appended to no session dispatch, and the counts are still taken off the tree.

**Background for the implementer, not text to write:** a test fix's implementer records each assumption as a line opening `**Assumption:** ` in its finding file (`plugin/agents/layer-implementer.md` → **Ask or assume.**). For a round's test fix that file is `<test_fix_findings_dir>finding_<K>.md`, where `<test_fix_findings_dir>` is `<state_dir>/test_fix_plans/<branch>_<gate_key>_round_<gate_round>/` (`plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup`'s token table). That folder is not `<fix_finding_dir>`, so the current sentence never reaches those lines.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/instructions/user_review_fixes_instructions_autonomous.md` (the `## Per-run statistics / Done summary` assumption sentence only)

**Work:**

- [ ] The **Unattended hands-on-review entry point** row, the clause on `flows/user_review_run_gates.graph.json`, says the graph runs the round's Run gates. Where they fail, it has the round's test fix plan written, reviewed and committed, then has each of its fixes implemented, reviewed layer by layer and committed with its review files before the next gate round, ticking `RG` when the gates pass. The closing clause says the engine session then starts at the first open entry of the ledger's `## Fixing` section: after the Run gates, or at `RG`, running the round's Run gates from G.0, when the gate launcher answered `in-session`. Drop "making and reviewing the open test fixes".
- [ ] `user_review_fixes_instructions_autonomous.md` → `## Per-run statistics / Done summary`: extend the sentence "Where the run driver implemented the round's fixes (… **A round the run driver started — after step 3.**), take their assumptions from the lines opening `**Assumption:** ` in the files under `<fix_finding_dir>`." so it also tells the session to take them from the lines opening `**Assumption:** ` in the files under `<test_fix_findings_dir>` of every gate round of this round's `<gate_key>`. State it as a direct instruction, with no added rationale and no description of how the driver works. Keep the existing citation and the `<fix_finding_dir>` half unchanged.

**Verification:**

- `grep -n "making and reviewing the open test fixes" plugin/docs/AUTONOMOUS_FLOW.md` finds nothing.
- `grep -n "in-session" plugin/docs/AUTONOMOUS_FLOW.md` shows the row naming the one hand-off left at `RG`.
- `grep -n "test_fix_findings_dir" plugin/instructions/user_review_fixes_instructions_autonomous.md` shows the Done-summary assumption sentence among its hits, and that sentence still names `<fix_finding_dir>`.

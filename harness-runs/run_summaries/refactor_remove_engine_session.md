# Run summary — refactor_remove_engine_session

## Task run

**Outcome:** ready for review — 51 commit(s) on refactor_remove_engine_session ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 15 of 15 done (230 of 230 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 1 of 1 findings fixed
- **Branch review:** converged on attempt 2
- **Review fixes:** 7 of 7 findings fixed
- **Skeptic review:** 4 of 4 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/refactor_remove_engine_session/statistics.md
- **Improvement observations:** 5 observation(s) logged → harness-runs/improvement_observations/refactor_remove_engine_session.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- none

**Dispositioned units:**
- Code review finding 2 — tool-layer guard refused the write to examples/notes-app/.claude/settings.autonomous.json, the profile re-render this finding asks for

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** Code review finding 2
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule — .claude/context/conventions.md → ## Shell assets: it cites the `<gate_launcher>` row of plugin/instructions/plan_orchestration_instructions_autonomous.md for the launcher's no-`$` rule, and Task 7 removes that binding. The restatement would cite the launcher's own header in cli/templates/scripts/launch-sandboxed-gates.sh, whose only caller is the run driver. Follow-up: a supervised `/devscene:analyze conventions` run or a hand edit.
  - plan writer: stale-rule — .claude/context/plugin.md → ## Where a new asset goes: it describes a command as 'a slash command a user or the watcher invokes', and after this branch the watcher invokes none. The restatement would name a user, or a shipped script such as remote-run.sh for read-mention. Follow-up: a supervised `/devscene:analyze plugin` run or a hand edit.
  - plan writer: stale-rule: .claude/context/conventions.md → `## Shell assets`, the rule that a call to a main-checkout wrapper carries no `$`, cites the `<gate_launcher>` row of `plugin/instructions/plan_orchestration_instructions_autonomous.md` for the launcher. This branch deletes that row. The restatement cites the run driver, `devscene-flow-host/src/devscene_flow_host/host/gate_round.py`, as the only issuer of `launch-sandboxed-gates.sh`. Route: a supervised `/devscene:analyze conventions` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md, the file placement row `a slash command a user or the watcher invokes`. After this branch the watcher starts only the run driver and invokes no slash command. The restatement says a slash command is one a user types, or, for `/devscene:read-mention`, one a script runs. Route: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/conventions.md → `## Shell assets`, the rule that a call to a main-checkout wrapper carries no `$`. It cites the `<gate_launcher>` row of plugin/instructions/plan_orchestration_instructions_autonomous.md for the launcher, and Task 7 removes that row. The restatement keeps the rule and drops the citation. Route: a supervised `/devscene:analyze conventions` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md, the file-placement table row `a slash command a user or the watcher invokes`. After this branch the watcher invokes no slash command. The restatement says a slash command is invoked by a user, or by a script in the case of `/devscene:read-mention`. Route: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/conventions.md → ## Shell assets: the rule on spelling a main-checkout wrapper call cites, for the launcher, the `<gate_launcher>` row of plugin/instructions/plan_orchestration_instructions_autonomous.md, which this branch removed; only the run driver issues launch-sandboxed-gates.sh now (devscene-flow-host/src/devscene_flow_host/host/gate_round.py). Follow-up: a supervised /devscene:analyze conventions or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/plugin.md → ## Where a new asset goes: the row 'a slash command a user or the watcher invokes' is false, since the watcher invokes no slash command any more; a person types them, and remote-run.sh runs /devscene:read-mention. Follow-up: a supervised /devscene:analyze plugin or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/conventions.md, the rule "A call to a main-checkout wrapper … carries no `$` at all", cites for the launcher "the `<gate_launcher>` row of `plugin/instructions/plan_orchestration_instructions_autonomous.md`". This branch removed that row, and only the run driver issues `launch-sandboxed-gates.sh` now (`devscene-flow-host/src/devscene_flow_host/host/gate_round.py`). Follow-up: a supervised restatement of that citation, by hand edit or `/devscene:analyze conventions`.

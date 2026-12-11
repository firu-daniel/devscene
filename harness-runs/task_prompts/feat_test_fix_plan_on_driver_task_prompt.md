`feat_test_fix_plan_on_driver` moves Phase G's test fix plan writing onto the run driver: G.2's `test-fix-plan-writer` and the `architecture-reviewer` gate over its plan, both `fixable: 0` routes with the park and its answer mode, and G.3's commit. Today the driver walks only the gate round (`task_run_gates`: G.0, G.1, the `pass` tick) and hands the engine session off at `G` on every `fail` and on G.0's `answer` and `fix` arms. After this branch the driver writes, reviews and commits the round's plan itself, and hands off at `G` only when the plan has open entries, so G.0's `fix` arm sends the engine session to G.4. This is the item **Test fix plan writing on the driver (G.2, G.3)** in the run-phases plan (the issue *graphscene: every run phase on graphs, in build order*). It follows *Feat macos run gates sandbox*, which lets local macOS runs walk Phase G on the driver, and *Chore run gates round end best effort*. The next item, **Test fix loop on the driver (G.4, G.5)**, builds on it.

**Copy into each issue** (from the run-phases plan):
- **What the phase keeps from the orchestrator:** the STOP / `AUTONOMOUS_STOP` checks, heartbeat lines, the `<escalate>` park, the PAUSE protocol and self-pause on overload (`autonomous_pause_and_ledger.md` §2), its ledger flip, and the clean-tree commit points (`plan_orchestration_instructions_autonomous.md` → `## Autonomous-fork commit points`).
- **What a new graph or engine row lands with:** `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`. A new engine row changes the graph hash, so after its merge and re-render every paused or in-flight run parks once on the graph-change question. A row whose entries should launch the driver also extends the watcher's `PLANNING_DRIVER_REVIEW_ENTRIES` mirror and the test that holds it to the flow host's entries (`cli/test/watcher-planning-driver.test.mjs`).

## Not this branch's work

- **Test fix loop on the driver** (G.4's fix loop, G.5's loop back as far as this branch does not take it, the `MAX_GATE_ROUNDS` park naming every round's log).
- *Chore run gates round end best effort*: ending a round, its tests and prose.
- **Run gates (`RG`)** for the user-review engine, which reuses this row with its own `<gate_key>`.
- **No orchestrator session left**: the `in-session` hand-off that remains for a disabled sandbox.



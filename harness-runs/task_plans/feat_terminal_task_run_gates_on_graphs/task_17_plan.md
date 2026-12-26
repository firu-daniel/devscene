### Task 17 — Take the gates out of the orchestration instructions

**Goal:** `plan_orchestration_instructions_autonomous.md` and the ledger's module no longer give the session of a typed task run any step of the gates, and still give it all it needs for the interactive tests with their fixes, the documentation phase and the closing steps.

**Depends on:** Task 16, by which `plugin/commands/branch-start-plan-autonomous.md` sends the session here twice: from its step for the interactive tests, at `E`, and from its step for the closing steps, at the first entry after `G`. Between the two, that command starts the flow host again. Task 15, which freed this fork from the check on the Phase G lookup. What the session finds the second time: `G` ticked, every test fix committed, no question of the gates open, and `<state_dir>/test_fix_plans/` holding the committed plans.

**Where this task stops.** `plan_orchestration_instructions_core.md`, `unit_loop_core.md`, `mode_contract.md` and the user-review files do not change: other flows run Phase G from them, and the graph cuts its prompts from the core.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] The opening: this fork runs the core's Phase E and Phase D. Where the core sends Phase E on to Phase G, the session flips `E` and returns to the calling command, whose steps start the flow host again. The fork cites no other fork for those steps. `## Override F` names row `E.3` alone. `## Override G` loses the flip point `G` and names Phase E alone where it speaks of a cap.
- [ ] The bindings and ``### `<escalate>` — the clarification reroute``: `<park_answer_lookup>` is `none`, since no phase this fork runs uses it and the core declares it. **The Phase G answer lookup.** goes. A pair whose origin opens `Phase G`, or names a later row of the task engine, is one no step of this fork reads; the sentence that forbids opening such an answer stays word for word. **A workflow park point.** stays for a fix of the interactive tests.
- [ ] `## Override I`: the bullet on `note:` lines covers the calls that ran the gates. The test fix plans stay an input, read from the committed files. `## Override L`: the item on gate runs that went uncollected goes, because the session starts none. On the fallback arm, the core's Run gates bullet is counted off the committed test fix plans, without its last clause.
- [ ] `## Autonomous-fork commit points`: the points the flow host makes include the gates, from the first round to the tick of `G`, after the session's Phase E commits.
- [ ] `autonomous_pause_and_ledger.md`: §1.5's orchestrator row is `E` and `Dd` to `D`, and `G` is resolved before the session reads the ledger for Phase D. In §1.7, **The Run gates entries.** keeps the rule for `RG` and drops the one that has a task run's session run Phase G. Correct any other sentence there that gives that session a gate to run.

**Verification:**

- No line of the fork or of the ledger's module has a typed task run's session start a gate, dispatch `test-fix-plan-writer`, fix a test finding or tick `G`.
- `git grep -nE "Phase G|G\.[0-5]|run-test-suite" -- plugin/instructions/plan_orchestration_instructions_autonomous.md` finds only pairs no step reads, entries resolved before, and figures counted off files.
- `git grep -n "task_plan_writing_instructions_autonomous" -- plugin/instructions/plan_orchestration_instructions_autonomous.md` finds only citations of `## Ask-vs-assume policy`.
- Every heading of the two files that another plugin file, `docs/instruction-files.md` or a test under `cli/test/` cites is unchanged.
- The fork's `<park_answer_lookup>` row reads `none`, and the sentence that opens *"Before Phase D, never open, quote or summarise a Phase G pair's"* is still in the ``### `<escalate>` — the clarification reroute`` section, byte for byte: `cli/test/run-gates-park-answer.test.mjs` asks for both.
- The tree guards these files select pass, each run through the single-file command.

**Deviations from plan:**

- The fork's `## Resolved values` row for `<test_cmd>` / `<typecheck_cmd>` is removed, which the plan did not name: no step left in the fork uses either token, and the row told the session how to run a gate.
- The Phase G grep also finds the opening's hand-back to the calling command and its ban on running Phase G. The first work item asks for that hand-back, so the verification bullet's list of allowed hits is one short.
- `cli/test/run-gates-park-answer.test.mjs` was not run: this task neither creates nor edits it, and it is no tree guard. Deferred to the Run gates phase. That the lookup row reads `none` and the no-read sentence is unchanged rests on reading the diff.

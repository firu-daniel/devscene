### Task 5 — State Phase A's driver path in the orchestration core and `AUTONOMOUS_FLOW.md`

**Goal:** A reader of the orchestration core or the flow overview learns that, on the opt-in script-driven path, the run driver walks Phase A itself and the engine session starts at the next open ledger entry; and the overview's ask-vs-assume paragraph says the implementer applies the policy too.

**Depends on:** Task 3, which makes `layer-implementer` apply `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy` (paragraph **Ask or assume.** in `plugin/agents/layer-implementer.md`). This task points at those; it restates neither.

**What the driver does — the facts to state, owned by the flow host.** With `execution.scriptDrivenPlanning` on, the watcher's run driver (`devscene-run-driver`) walks the `task_implementation` row of its phase table — the unit loop's row `A` over the story index, `<per_unit_review>` off, one headless `layer-implementer` session per unit — commits each unit, ticks ledger entry `A` once no readiness entry is open, and hands the engine session off at the next open ledger entry. An answered escalation of a unit reaches that unit's next implementer dispatch on a `context_notes:` line, verbatim between the untrusted-data markers. With the key off, the engine session runs Phase A as written.

**Where this task stops.** The code is Tasks 7–12; the watcher's readiness is Task 2; the developer documents are Task 15. `plugin/instructions/unit_loop_core.md` is unchanged: its row `A` cells and loop body hold on both paths.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase A — Task plan implementation`
- `plugin/docs/AUTONOMOUS_FLOW.md` — the paragraph naming the **ask-vs-assume policy**, and the place it describes what the opt-in script-driven path runs

**Work:**

- [ ] `## Phase A — Task plan implementation`: add one paragraph after the existing two, in the shape of `plugin/instructions/task_plan_writing_instructions_core.md`'s opening paragraph (*"On the opt-in script-driven planning path no session reads this file …"*): on that path no session runs this phase — the run driver walks row `A` as above, and the engine session enters with `A` already `[x]`, so its ledger resume starts at the next open entry. Keep the core literal-free (`.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`, rule 4): name `<scripts_dir>/flows/task_implementation.graph.json` with its placeholder, and no slash-command name or adopter value.
- [ ] `AUTONOMOUS_FLOW.md`: in the paragraph introducing the ask-vs-assume policy, add that `layer-implementer` applies it to its own unit, recording an assumption as an `**Assumption:**` line in the unit's per-task file, which the branch reviewers judge — cite `${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **Ask or assume.** rather than restating it.
- [ ] `AUTONOMOUS_FLOW.md`: where the overview describes what the script-driven path covers, extend it from planning to planning and Phase A, with the hand-off stated as above. Read the file's `**Who reads this:**` statement first and keep to its register; touch no other paragraph.

**Verification:**

- `git grep -n "task_implementation" -- plugin/instructions/plan_orchestration_instructions_core.md plugin/docs/AUTONOMOUS_FLOW.md` finds the new statements.
- `git grep -n "^## Phase A — Task plan implementation$" -- plugin/instructions/plan_orchestration_instructions_core.md` still finds the heading unchanged.
- The new core paragraph names no adopter value (`git grep -n "harness-runs\|scripts/flows" -- plugin/instructions/plan_orchestration_instructions_core.md` prints nothing new).

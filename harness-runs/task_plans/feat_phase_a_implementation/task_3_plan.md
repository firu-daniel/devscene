### Task 3 — `layer-implementer` applies ask-vs-assume and records `**Assumption:**` lines

**Goal:** Move the ask-vs-assume judgement for an implementation gap into `layer-implementer` itself: a low-stakes, reversible gap is assumed and recorded in the unit's per-task file as its own `**Assumption:**` line; a `blocker` is returned only for a high-stakes, irreversible or security choice. The policy's owner names the implementer as a reader, and the session path's `<escalate>` parks an implementer blocker without judging it again — matching the run driver, which parks on every blocker and has no judgement to apply.

**The contract this task fixes for later tasks.** The record is one line per assumption, opening with the literal `**Assumption:** ` (bold label, colon, one space), placed under the per-task file's `**Deviations from plan:**` note — Task 4's reviewers find these lines by that literal, and Task 6's check holds the literal identical across `layer-implementer`, `branch-reviewer` and `skeptic-reviewer`. Do not vary it.

**Where this task stops.** The reviewers' read is Task 4's; the orchestration core's Phase A note and `plugin/docs/AUTONOMOUS_FLOW.md` are Task 5's; the driver's delivery of an answered escalation is Task 9's. Listing assumptions in the Done summary is its own item and not this branch's.

### Targets

- `plugin/agents/layer-implementer.md` → `## Working modes` → `### Semi-autonomous and autonomous modes`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md` → ``### `<escalate>` — the clarification reroute``

**Work:**

- [ ] `layer-implementer.md`: after the **Plan-deviation handling.** paragraph, add a paragraph headed **Ask or assume.** stating: where the detail file leaves a decision open, apply `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`; a low-stakes, reversible gap is assumed — implement it and record it as its own `**Assumption:** <what you assumed, and why it is reversible>` line under the detail file's `**Deviations from plan:**`, one line per assumption, never in the story index; return an `outcome` of `blocker` for such a gap only when the policy says ask. Then one sentence: a `context_notes:` carrying an answered escalation of this unit is the ruling on the question it answers. State only behaviour — `.claude/context/plugin.md` → `## Writing agent prose`, *"An agent's growth is paid for by behaviour"*; no rationale.
- [ ] In the same file, check the `### Return fields` → `blocker` bullet and the **Standing-prohibition disposition.** paragraph's list of transient stops still read true against the new paragraph; change them only where they would contradict it (a gap the policy assumes is no longer a blocker).
- [ ] `task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`: keep the heading byte-identical (the section's own **Anchors resolved from outside this file.** paragraph forbids a rename). Add one bullet: `layer-implementer` applies this policy to its own unit (`${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **Ask or assume.**), recording each assumption as an `**Assumption:**` line under that unit's per-task file's `**Deviations from plan:**`, never in the story index, where the branch reviewers judge it against the diff; its `blocker` is the policy's *ask*. Leave the planner's `> Assumption:` record and the closing *"Every assumption is recorded in the story plan and rolled up in the Done summary"* sentence true for the writers it was written for — restrict that sentence to the plan writers rather than claiming the Done summary lists an implementer's assumptions.
- [ ] `plan_orchestration_instructions_autonomous.md` → ``### `<escalate>` — the clarification reroute``: the opening paragraph names *"two exceptions"* that escalate without consulting the policy; make them three by adding a `layer-implementer` blocker, which that agent returns only after applying the policy itself (`${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **Ask or assume.**). Change nothing else in the subsection.
- [ ] Before saving, run `git grep -in "ask-vs-assume" -- plugin` and read each hit: no citer outside these three files may now state that only plan writers apply the policy. A hit that does is outside this task's targets — report it in your return's `flags` rather than editing it.

**Verification:**

- `grep -n "\*\*Assumption:\*\* " plugin/agents/layer-implementer.md plugin/instructions/task_plan_writing_instructions_autonomous.md` finds the literal in both files.
- `grep -n "^## Ask-vs-assume policy$" plugin/instructions/task_plan_writing_instructions_autonomous.md` still finds the heading.
- The `<escalate>` subsection names three exceptions, and the policy section names `layer-implementer` with its record form.

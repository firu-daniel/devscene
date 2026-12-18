### Task 18 — Record the cap change and any missing driver fact in `docs/flow-graph-walker.md`

**Goal:** Two things this branch removed from the plugin's instruction files belong in the developer document that owns them: how many places state the planning cap, and what the run driver does in each phase.

**Depends on:** Tasks 2, 9, 13, 15 and 16. Task 2 reduced the cap check to the halt message. Tasks 9, 13 and 15 cut the driver paragraphs from the two cores, and Task 16 the driver sentences from the autonomous fork.

**How to edit.** This document is a decision record. Add dated entries in its own form, `**Changed <date> (`<branch>`).**`, with the date of the change and this branch's name, `chore_planning_instructions_minimal_prose`. Rewrite no earlier entry and no heading.

### Targets

- `docs/flow-graph-walker.md`

**Work:**

- [ ] Under `### The iteration cap — the graph owns it, the core keeps two descriptions held by a check`, add an entry: the core now states the cap once, in the halt message of `## Safety contract` step 2; step 4's sizing sentence is gone, and `cap-matches-core` reads the halt message alone (`devscene-flow-host/tests/core_agreement.py` → `_ANCHORS`). Changing the cap is an edit to the graph's `counters.iteration.cap` and to that message.
- [ ] Read the removed driver paragraphs in the version before this branch: `git show origin/dev:plugin/instructions/plan_orchestration_instructions_core.md` and the same for `task_plan_writing_instructions_core.md`, each paragraph opening `On the opt-in script-driven planning path`. Check every fact in them against this document's section for that phase: `### Phase A — the implementation row`, `### Phases A1.5 and A2 — …`, `### Phases B and C — …`, `### Phase C2 — …`, `### Phase G — …`, the four `### Phase D — …` sections, and for planning `### Why the prompts come from the pinned plugin's core`.
- [ ] For each fact no section states, confirm it against `devscene-flow-host/src/devscene_flow_host/` and add it as a dated entry to the matching section, citing the module. One fact to look for by name: the headings and fence counts under `## Loop` and `## UI-test-plan write loop` of the planning core are what `host/agent_prompts.py` → `CorePromptBuilder` reads. If every fact is already stated, add nothing and say so in the return.

**Verification:**

- `git diff HEAD -- docs/flow-graph-walker.md` only adds lines.
- Each symbol and heading a new entry cites exists: search for it.
- The return lists, per removed paragraph, the section that already states its facts, or the entry added.

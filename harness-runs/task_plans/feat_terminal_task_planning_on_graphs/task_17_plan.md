### Task 17 — Give the implementation half what it needs after the flow host's planning

**Goal:** `plan_orchestration_instructions_autonomous.md` finds everything itself after planning, on a fresh run and on a resumed one, and no longer leans on planning steps the session did or on sections Task 18 removes.

**Depends on:** Task 16 for the ledger module's text. From the flow host the session finds: a ledger with `P0` to `P3` resolved, the committed plan, the answered questions of later phases still at the top level of `<state_dir>/clarifications/<branch>/`, and the plan writer's report in `<state_dir>/run_summaries/<branch>_reports.json`.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/run_reports.md`

**Work:**

- [ ] ``### `<escalate>` — the clarification reroute``: replace the paragraph that returns a parked run's pairs through the planner's Override 2(a). State it here: a pair is read only by the step its question's origin names. An origin opening `Phase G` is read by G.0, `Phase B review questions` and `Phase C2 review questions` by the answer re-dispatch, and one naming `task_implementation` or another row of the task engine belongs to the unit or step it names. Carry over word for word: *"Before Phase D, never open, quote or summarise a Phase G pair's `answer_<n>.md`: tell the pair's origin from its `question_<n>.md` alone."*
- [ ] `## Override I`: the plan's corpus staleness is read from the reports record, `reports` → `task-plan-writer` → `corpus_staleness`, never from a return this session may not have seen; an absent file or key means none. The same source serves the core's Corpus staleness bullet on Override L's fallback arm. A `note:` line of the planning calls that names a retry, a refused return or a failed push is an observation of this run.
- [ ] `## Autonomous-fork commit points`: the task flow's planning points, from the re-screened input to the task plan, become one point, made by the flow host before this fork starts. The user-review flow's list does not change.
- [ ] `run_reports.md`: only the reviewers' returns are recorded by a session. Drop `task-plan-writer` from **Which returns.**, since the flow host records it on every route that keeps the record.

**Verification:**

- `git grep -nE "task_plan_writing_instructions_autonomous" -- plugin/instructions/plan_orchestration_instructions_autonomous.md` names `## Ask-vs-assume policy` alone.
- Both review-question origins, `Phase G test-fix-plan-writer` and the no-read sentence stand in the reroute section.
- `run_reports.md` still states the file, the call, the commit and the best-effort rule for the reviewers.

**Deviations from plan:**

- The reroute section says where a question file names its origin and that the first matching case decides. The flow host writes a review park as the title `Phase B review questions` with a `Raised by: task_branch_review …` line, and a Phase G park as an `Origin: Phase G …` line under a `task_run_gates` raiser, so the plan's cases overlap without an order.
- The re-screened input edit was listed once, in the task flow's list, for every engine. The task flow's part is now inside the flow host's one point; the user-review round's part moved to that list's lead sentence, because the user-review list itself does not change.

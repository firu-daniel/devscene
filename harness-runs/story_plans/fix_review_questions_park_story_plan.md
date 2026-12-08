# Story: Every end-of-branch review question parks the run

## Context

Today `branch-reviewer` (Phase B) and `skeptic-reviewer` (Phase C2) return `questions`, the decisions a review declined to take, and the orchestration core carries them unread to the Done summary. A run then finishes "ready for review" with a regression, or an open choice, mentioned only at its end. This branch makes every review question stop the run and ask the user, with no severity grading. The answer goes back to the reviewer, which turns it into an implementable finding or into none, and the meta-review then grades the adjusted index. The rule holds in every mode of the engine session: semi-autonomous, autonomous headless and autonomous interactive. The run driver's Phases B and C2, the user-review engine's reviewers and the per-run Done-summary file are other items' work.

The design follows the existing Phase G answered park:
- The reviewer's index is committed before the park, so a remote job does not lose it.
- A resumed session finds the answer through the fork's `<park_answer_lookup>`.
- The answer reaches the reviewer as file paths on a `Park answer:` clause.
- The reviewer records `Park answer consumed:` in its index, so an answer archived before it was read is still found.

A live answer is appended verbatim after a `live answer` line, without the untrusted-data markers, as the user decided. No `untrusted_input.md` citation is added.

All targets are plugin prose except one `cli` test task. **Ship-order exception:** that `cli` task ships last, against the configured layer order, because it reads the text every plugin task writes. Real behaviour is tried by hand on a throwaway branch, never as a unit's evidence.

**Top risks:** The likeliest failure is a resumed autonomous run feeding the review answer to `task-plan-writer` through the planning fork's Override 2(a), which would rewrite a converged plan. Task 4 guards that, and the script-driven planning driver is safe because it returns `PlanningDone` before it reads any pairs. The second is the route's literals drifting apart across six files, so that the reviewer never sees the answer. Task 6's static check holds them aligned, and Task 2 states the route once. The third is a resume that regenerates the review instead of answering into it, which would lose the answered question. Task 2 makes the pending-answer test read the committed index's marker, and Task 3 keeps `Bg` and `C2g` unflipped by the commit made before the park.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below from top to bottom, and the commit step flips each one to `[x]` as that task's commit lands.

**Only the committing role flips a marker.** In every flow that runs the unit loop, that is the commit step, `commit-on-branch.sh --unit`. In the supervised flow, which runs no unit loop, it is the orchestrator itself. An implementer never changes a marker here, and never edits any other line of this section, in an index a run is iterating.

`[ ]` markers anywhere else, such as sub-step bullets inside the per-task files, are informational only. The commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/fix_review_questions_park/task_<K>_plan.md`.

1. [x] **Task 1** — Make `branch-reviewer` and `skeptic-reviewer` write each question for the user and take the answers back _(layer: plugin)_ _(points: 20)_
2. [x] **Task 2** — Park every Phase B and Phase C2 review question in the orchestration core, and send the answer back to the reviewer _(layer: plugin)_ _(points: 20)_
3. [x] **Task 3** — Bind `<ask>` for review questions in both orchestration forks, and widen their review-park lookup _(layer: plugin)_ _(points: 15)_
4. [x] **Task 4** — Keep the planning fork from feeding a review-question answer to `task-plan-writer` _(layer: plugin)_ _(points: 8)_
5. [x] **Task 5** — Bring the mode contract, the ledger module and the flow descriptions in line with the review-question park _(layer: plugin)_ _(points: 15)_
6. [ ] **Task 6** — Hold the review-question park's literals aligned across the core, both forks, the planning fork and both reviewers _(layer: cli)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Each item of `branch-reviewer.questions` and `skeptic-reviewer.questions` stops the run and asks the user, with no severity grading."*

**Derivation entry 1 — sites naming the review questions or their old hand-off disposition (command).** Re-run verbatim from the checkout root:

```
git grep -nE 'branch-reviewer\.questions|skeptic-reviewer\.questions|Review questions|retained, not acted on|who owes|decision owed' -- plugin docs
```

**Derivation entry 2 — sites that route an answered pair by its origin, or bind the park-answer lookup (command).**

```
git grep -nE 'origin that opens .Phase G|Which Phase G answers G\.0 consumes|park_answer_lookup' -- plugin
```

**Derivation entry 3 — sites stating which parks bypass the ask-vs-assume policy, or when a review's `*g` entry resolves (command).**

```
git grep -nE 'One halt sits outside|without consulting the (ask-vs-assume )?policy|Branch review generated|a review is committed|index is committed' -- plugin
```

**Derivation entry 4 — the commands that summarise what Phases B and C2 do to the user (command).**

```
git grep -nE 'dispatch the .(branch|skeptic)-reviewer. agent' -- plugin/commands plugin/docs
```

**Derivation entry 5 — standing-artifact rows (procedure).**
- **First step, runnable:** `grep -nE '^## |^- ' harness-runs/lessons.md`.
- **Artifact:** the lessons ledger.
- **Traversal:** its topic headings in file order, then the one-line rules under each.
- **Decision rule:** a rule is reached when it states when a park's answer is consumed, archived or delivered, or when a park is honoured on resume.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Rows a task changes that no entry reaches are allowed in addition. An entry whose output holds a site with no row is a defect in this register.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/agents/branch-reviewer.md` → `## Findings format` ("naming the decision owed and who owes it") | — | entry 1, `decision owed` | `change` | Task 1 |
| 2 | `plugin/agents/branch-reviewer.md` → `### Return fields`, `questions` | — | entry 1, `decision owed` | `change` | Task 1 |
| 3 | `plugin/agents/skeptic-reviewer.md` → `## Findings format` ("naming the decision owed and who owes it") | — | entry 1, `decision owed` | `change` | Task 1 |
| 4 | `plugin/agents/skeptic-reviewer.md` → `### Return fields`, `questions` | — | entry 1, `decision owed` | `change` | Task 1 |
| 5 | `plugin/schemas/branch-reviewer.return.json` → `questions` `description` | — | entry 1, `who owes` | `change` | Task 1 |
| 6 | `plugin/schemas/skeptic-reviewer.return.json` → the `PASS` variant's `questions` `description` | — | entry 1, `who owes` | `change` | Task 1 |
| 7 | `plugin/schemas/skeptic-reviewer.return.json` → the `FAIL` variant's `questions` `description` | — | entry 1, `who owes` | `change` | Task 1 |
| 8 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### B.1` ("retained, not acted on") | — | entry 1, `branch-reviewer.questions` | `change` | Task 2 |
| 9 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### C2.1` ("retained, not acted on") | — | entry 1, `skeptic-reviewer.questions` | `change` | Task 2 |
| 10 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### D.2 Done summary`, the `Review questions` bullet | — | entry 1, `Review questions` | `change` | Task 2 — bullet deleted |
| 11 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Mode contract — bindings this file uses`, `<park_answer_lookup>` row | — | entry 2, `park_answer_lookup` | `change` | Task 2 |
| 12 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates`, the vocabulary note naming `<park_answer_lookup>` | — | entry 2, `park_answer_lookup` | `no-change` | Phase G's own binding note; the review park is stated in the new section, not in Phase G |
| 13 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` (the pending arm, **Pending an answer.**, the `none` rule, **Which Phase G answers G.0 consumes.**) | — | entry 2, `park_answer_lookup` / `Which Phase G answers` | `no-change` | Phase G's park is unchanged; Task 2's new section cites G.0's committed-version rule rather than restating it |
| 14 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override I`, **A review's questions are not an observation.** | — | entry 1, `branch-reviewer.questions` | `change` | Task 3 |
| 15 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract — bindings`, `<park_answer_lookup>` row | — | entry 2, `park_answer_lookup` | `change` | Task 3 — sentence appended, Phase G command kept byte for byte |
| 16 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → ``### `<escalate>` — the clarification reroute``, the **Headless / watcher entry point** bullet ("origin that opens `Phase G`") | — | entry 2, `origin that opens` | `change` | Task 3 — review-question carve-out |
| 17 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → **The Phase G answer lookup.** | — | entry 2, `origin that opens` / `park_answer_lookup` | `no-change` | Phase G only |
| 18 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → ``### `<escalate>` — the clarification reroute``, the opening paragraph ("with three exceptions … without consulting the policy") | — | entry 3, `without consulting the policy` | `no-change` | It lists `<escalate>` exceptions; the review park is `<ask>`, stated by Task 3's new **A review question.** paragraph |
| 19 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → **A workflow park point.** | — | entry 3, `without consulting the ask-vs-assume policy` | `no-change` | Unrelated park |
| 20 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G`, the `A1.5g` bullet ("index **is committed**") | — | entry 3, `index is committed` | `no-change` | Phase A1.5 raises no questions |
| 21 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G`, the `Bg` bullet | — | entry 3, `index is committed` | `change` | Task 3 |
| 22 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G`, the `C2g` bullet | — | entry 3, `index is committed` | `change` | Task 3 |
| 23 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G`, the paragraph opening "Each `*g` flip fires once its phase reached a **recorded outcome**" | — | read beside rows 21–22; no entry reaches it | `change` | Task 3 |
| 24 | `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md` → `## Mode contract — bindings`, `<park_answer_lookup>` row | — | entry 2, `park_answer_lookup` | `change` | Task 3 |
| 25 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 2 — resumability`, case (a) | — | entry 2, `origin that opens` | `change` | Task 4 |
| 26 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format …`, **Consume-then-archive** bullet | — | entry 2, `origin that opens` / `Which Phase G answers` | `change` | Task 4 |
| 27 | `plugin/instructions/mode_contract.md` → `## Binding vocabulary`, `<park_answer_lookup>` row | — | entry 2, `park_answer_lookup` | `change` | Task 5 |
| 28 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3`, the `*g` definition ("a review is committed") | — | entry 3, `a review is committed` | `change` | Task 5 |
| 29 | `plugin/instructions/autonomous_pause_and_ledger.md` → the ledger template line `Bg.     Branch review generated & committed` | — | entry 3, `Branch review generated` | `no-change` | `Bg` still flips at B.3's commit, which this line names |
| 30 | `plugin/docs/AUTONOMOUS_FLOW.md` → "One halt sits outside that policy" | — | entry 3, `One halt sits outside` | `change` | Task 5 |
| 31 | `plugin/commands/branch-implement-plan-semi-autonomous.md` → the `- **Phase B:**` summary bullet | — | entry 4 | `change` | Task 5 |
| 32 | `plugin/commands/branch-implement-plan-semi-autonomous.md` → the `- **Phase C2:**` summary bullet | — | entry 4 | `change` | Task 5 |
| 33 | `plugin/instructions/code_review_instructions.md` → `## Flow` step 3, the `returned` route presenting `branch-reviewer.questions` | — | entry 1, `branch-reviewer.questions` | `no-change` | The standalone review ends by presenting each question to the user, who is the person a park would ask (task prompt, Leads) |
| 34 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## Override 2 — resumability`, case (a) | — | entry 2, `origin that opens` | `no-change` | A user-review round starts after the task run is done, so every review-question pair has been consumed and archived by then |
| 35 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `<park_answer_lookup>` row, **On resume**, **The Phase G answer lookup.** | — | entry 2, `park_answer_lookup` / `origin that opens` | `no-change` | This flow runs no Phase B or C2; its reviewers are another item's (*Fix-plan writing (`R1` / `R2`)*) |
| 36 | `plugin/instructions/user_review_fixes_instructions_core.md` → `<park_answer_lookup>` row | — | entry 2, `park_answer_lookup` | `no-change` | Consumed by the cited Phase G only (`mode_contract.md` rule (5)) |
| 37 | `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md` → `<park_answer_lookup>` row | — | entry 2, `park_answer_lookup` | `no-change` | Same as row 36 |
| 38 | `docs/run-phases-graph-research/README.md` → "R1–R4 is the first decision owed" | — | entry 1, `decision owed` | `no-change` | A research record's own phrase, unrelated to review questions |
| 39 | `harness-runs/lessons.md` → *"An answered park is archived only once the unit it rules on has landed …"* | — | entry 5, rule names answer archiving | `no-change` | Honoured: Task 2 judges consumption from the committed index's marker, and the lookup also searches `answered/` |
| 40 | `harness-runs/lessons.md` → *"A park is left only by its answer …"* | — | entry 5, rule names a park on resume | `no-change` | Honoured: an unanswered review park leaves no pair for the pending-answer test, and the watcher does not resume it |
| 41 | `harness-runs/lessons.md` → *"A park the run cannot honour on resume is not a park …"* | — | entry 5, rule names a park on resume | `no-change` | Honoured: the index is committed and pushed before the park, so a remote job's resume finds it |

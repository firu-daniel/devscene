`fix_review_questions_park` makes a review question stop the run. Today `branch-reviewer` (Phase B) and `skeptic-reviewer` (Phase C2) return `questions`, the decisions a review declined to take, and the orchestrator carries them verbatim to the Done summary. The run then finishes "ready for review" with a regression or an open choice mentioned only at the end. This first happened on `feat_graphscene_function_nodes`: both reviewers found a regression whose fix needed a choice between three options, filed it as a question, and it surfaced only in the Done summary. It happened again on `feat_phase_a_implementation` (park-exit archiving) and on *Feat implemented branch reviews* (a stale uncommitted review index).

Why now: this branch comes just before *Phases B and C* in the run-phases plan (the issue *graphscene: every run phase on graphs, in build order*). Once Phase B runs on the run driver, a question cannot reach the Done summary at all, because the engine session that writes the summary never sees a driver dispatch's return. This branch settles the rule on the engine-session path, and the driver items wire the same rule.

## Decided

- **Every review question parks** (decided 2026-12-08). Each item of `branch-reviewer.questions` and `skeptic-reviewer.questions` stops the run and asks the user, with no severity grading. A question is by definition a decision the reviewer declined to take: anything it can settle is a finding (`plugin/agents/branch-reviewer.md` and `plugin/agents/skeptic-reviewer.md` → `## Findings format`, *"Every finding must be implementable as written, by an implementer that makes no decision of its own"*).
- **The answer goes back to the reviewer** (decided 2026-12-08). The reviewer is re-dispatched with the answers appended to adjust its index, so each answer becomes an implementable finding, or none. The meta-review then runs over the adjusted index. This is how the plan writers' questions already work.
- **Every mode of the engine session** (decided 2026-12-08). `execution.scriptDrivenPlanning` defaults to `false`, so the engine session still runs Phases B and C2 for every adopter who has not opted in. The rule holds in supervised, semi-autonomous and autonomous runs, each through its own park or ask binding.
- **The driver side is not this branch's** (decided 2026-12-08). The run driver's Phase B parks on the same rule in *Phases B and C*, and its Phase C2 in *Phase C2, skeptic review*.

## Leads

_Starting points from the research, not requirements. The planning session decides what holds._

- **Where questions are retained today:** `plugin/instructions/plan_orchestration_instructions_core.md` → `### B.1` (*"retained, not acted on … Carry them verbatim to `### D.2 Done summary`"*), `## Phase C2` → C2.1 (*"exactly as in Phase B.1"*), `### D.2 Done summary` → the **Review questions** bullet (*"a hand-off line, never a gate"*), and `plan_orchestration_instructions_autonomous.md` → *"A review's questions are not an observation."* The standalone `/devscene:branch-review` presents them (`code_review_instructions.md`, its `returned` route). It ends at presenting anyway, so it may need no change.
- **Where questions are produced:** the `questions` return field in both agent files (`branch-reviewer.md`: *"one item per decision owed under `## Findings format`, naming the decision and who owes it"*; in the skeptic, on `PASS` and `FAIL`). Check whether "who owes it" still means anything once the user owes every question.
- **The writers already park, so copy them:** `task-plan-writer` and `ui-tests-plan-writer` route `questions` through `<ask>` and are re-dispatched with each answer appended (`task_plan_writing_instructions_core.md`, the writer steps and the round's routing); `user-review-fix-plan-writer` does the same (`user_review_fix_plan_writing_instructions_core.md`, `## Flow` step 5); `test-fix-plan-writer` `<escalate>`s its questions (core `### G.2`). On the headless path a park is one `question_<n>.md` under `<state_dir>/clarifications/<branch>/` (`task_plan_writing_instructions_autonomous.md`, the headless entry point).
- **Where the park falls in Phase B:** B.1's questions arrive before the B.2 meta-review and the B.3 commit. If the park comes first, the uncommitted index waits on disk until the resume, with `Bg` still `[ ]`. `restore-run-copy.sh` leaves `<state_dir>/` alone (`docs/flow-graph-walker.md` → *"The two parks' advice is settled"*), so the index survives, and the resumed session must re-dispatch with the answers rather than regenerate from nothing. The alternative is to commit first and then park. Check how §1.7's "first `[ ]` is the resume point" reads either way (`autonomous_pause_and_ledger.md`).
- **The skeptic's PASS with questions:** C2.1 writes no file on `PASS`, yet `questions` are allowed on `PASS`. The re-dispatched skeptic may turn a PASS into a FAIL with an index, and the `C2g` / `C2m` flip rules must still hold.
- **Caps:** decide whether an answer re-dispatch counts against B.2's and C2.2's `>= 5` meta-review cap, and what stops a reviewer that keeps returning questions after each answer.
- **The Done summary's Review questions bullet:** once every question parks, it can list the questions asked and answered this run (from the clarification files), or go. The per-run summary file belongs to *Completion check, `D` flip and Done summary*.
- **Wording elsewhere:** grep `questions` and "retained" under `plugin/docs/` and `docs/` for statements that review questions are hand-off lines only.
- **Real behaviour** is tried by hand on a throwaway branch where a reviewer returns a question, never as a unit's evidence.

## Not this branch's work

- **The run driver's Phase B and its fix loop**, which park on review questions by this branch's rule: *Phases B and C, the end-of-branch review and its fixes*. It also owns removing a stale, untracked review index before a reviewer dispatch.
- **The run driver's Phase C2**: *Phase C2, skeptic review*.
- **The user-review engine's reviewers**: *Fix-plan writing (`R1` / `R2`)* checks whether they put decisions into `questions` too.
- **The per-run Done-summary file**: *Completion check, `D` flip and Done summary*.


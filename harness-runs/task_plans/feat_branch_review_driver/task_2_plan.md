### Task 2 — State the branch review row's driver path in the orchestration core and `AUTONOMOUS_FLOW.md`

**Goal:** On the opt-in script-driven path the run driver now walks Phases B and C as one graph, `<scripts_dir>/flows/task_branch_review.graph.json`. The orchestration core states that path once, in each phase's own section, as it already does for Phases A, A1.5 and A2. The plugin's flow description names the new graph in its routing row.

**What the driver does, which these notes state.** Each item below is settled for this branch:
- One headless `branch-reviewer` session is given B.1's dispatch block. Then `review-plan-reviewer` is given B.2's block. A meta `FAIL` re-dispatches the writer with B.2's revision sentence, under B.2's `>= 5` cap counted within one drive — as B.2 resets `iteration` at each loop start — and escalates at the cap. Each meta-review file takes `<review_plan_review_folder>`'s next free index.
- A meta `PASS` commits the review with `<commit_call> --unit review_plan_file --plan <code_review_path> --extra <review_plan_review_folder> --flip Bg`, then flips `Bm` alone. It then runs the unit loop's row `C` with no per-unit review step and one `review_item` commit per finding, then flips `C`. The engine session therefore enters at Phase C2.
- Every `` `branch-reviewer.questions` `` item parks, ungraded. Before the park the driver issues B.3's call with no `--flip`, pushes, and leaves `Bg` `[ ]`. The park's question file carries the title `Phase B review questions` and the line `Review park: <code_review_path>`. Its `Raised by:` line is the driver's, so the watcher relaunches the driver once it is answered.
- A resumed drive finds a pending answer as `## Review questions — every one parks` → **A resumed session.** does. It re-dispatches `branch-reviewer` with that section's B form ending in ` Park answer: <question_file> + <answer_file>.`, advancing no meta iteration, and the meta-review runs over the adjusted index.
- A `blocker`, or the cap, parks. That answer reaches the reviewer's next dispatch on a `context_notes:` line.
- Before the generating dispatch, an index and findings folder git does not track are removed. The same holds for Phases A1.5 and A2.
- No node runs the review sweep: the reviewer's own Pass 0 does.

**Where this task stops.** It writes prose only. The graph is Task 1's, and the host code it describes is Tasks 4–19's. The `Bg` / `Bm` order in the autonomous fork's `## Override G` and in `autonomous_pause_and_ledger.md` is Task 3's; do not edit those files. Change none of the review-question park's literals in the core — the two answer forms, `Park answer:`, `live answer`, the origins and the `Review park:` line. A `cli` source guard holds them across six files. This file is an instruction core: `plugin/instructions/mode_contract.md` rule (4) applies, so it carries no slash-command name and no absolute machine path. `devscene-run-driver` already appears in the existing notes.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase B — End-of-branch general review` (a closing paragraph after `### B.3 Commit the review file`'s text) and `## Phase C — Review plan implementation` (a closing paragraph)
- `plugin/docs/AUTONOMOUS_FLOW.md` → the planning-loop routing row

**Work:**

- [ ] `## Phase B`: after B.3's closing parenthesis, add one paragraph opening `On the opt-in script-driven planning path no session runs this phase:`, in the shape of `## Phase A2`'s last paragraph — read it. State the points above that are Phase B's — the dispatches, the meta loop and its cap, the review commit with `--flip Bg` then `Bm` alone, the question park and its resume, the escalation carrier, the stale-index removal and the sweep — citing `## Review questions — every one parks` → **Commit, then ask.** and **A resumed session.** by heading rather than restating them. End with `Off that path, this phase runs as written above.`
- [ ] `## Phase C`: after its last paragraph, add one paragraph opening the same way. The same graph, `<scripts_dir>/flows/task_branch_review.graph.json`, walks the unit loop's row `C` with no per-unit review step and one `review_item` commit per finding, then ticks `C` once no readiness entry is open. The engine session therefore enters at Phase C2 with `C` resolved. End with `Off that path, this phase runs as written above.`
- [ ] Phase A2's note says *"The engine session therefore enters at Phase B with `A2f` already resolved."* Leave it unchanged: it is still true of a run whose Phase B is not driven, and the Phase B note states the rest.
- [ ] `plugin/docs/AUTONOMOUS_FLOW.md`, the routing row: *"That path covers planning, Phase A and the implemented-branch reviews"* becomes *"That path covers planning, Phase A, the implemented-branch reviews and Phases B and C"*. After `flows/task_architecture_review.graph.json` and its fix loops, add `then walks flows/task_branch_review.graph.json — the branch review, its meta-review and the fix loop over row C —`. Add `## Phase B — End-of-branch general review` and `## Phase C — Review plan implementation` to the cited core headings. Keep every other cell.

**Verification:**

- `grep -n "task_branch_review" plugin/instructions/plan_orchestration_instructions_core.md plugin/docs/AUTONOMOUS_FLOW.md` finds the two new paragraphs and the routing row.
- `git diff` shows no line changed inside the core's `## Review questions — every one parks` section: the notes cite it and never restate it.
- The core still carries one fenced block under `### B.1 Generate the review plan` and one under `### B.2 Meta-review the review plan`. The driver cuts both prompts from them (Task 16's check 10).

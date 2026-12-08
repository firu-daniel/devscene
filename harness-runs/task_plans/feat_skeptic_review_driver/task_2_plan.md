### Task 2 — State Phase C2's driver path in the orchestration core and `AUTONOMOUS_FLOW.md`, one fenced block under C2.1 and C2.2

**Goal:** The orchestration core states what the run driver does with Phase C2 on the opt-in script-driven path, Phase C's driver note stops saying the engine session enters at C2, and the two headings the driver cuts its prompts from each carry exactly one fenced block at column 0.

**Why the blocks move.** The driver cuts the skeptic's prompt from `### C2.1 Generate the skeptic review` and the meta-review's from `### C2.2 Meta-review the skeptic review` (`devscene-flow-host/src/devscene_flow_host/records/prompt_blocks.py` → `read_prompt_blocks`: only a line *starting* with three backticks is a fence, and the node needs exactly one block under its heading). Today C2.1 carries two fenced blocks — the heartbeat and the dispatch block — and C2.2's dispatch block is indented under its list item, so it carries none. B.2's block was moved to column 0 for the same reason.

**What the driver does — state it once, in the core.** With `execution.scriptDrivenPlanning` on, after Phase C the driver walks `<scripts_dir>/flows/task_skeptic_review.graph.json`:
- Before the generating dispatch, and before an answer re-dispatch, it removes a `<skeptic_review_path>` and a `<skeptic_review_findings_dir>` git does not track.
- One headless `skeptic-reviewer` session is given C2.1's dispatch block.
- A question-free `PASS` ticks `C2g`, then `C2m` and `C2f`, each alone, with no artifact.
- On `FAIL`, `review-plan-reviewer` is given C2.2's block, each meta-review file taking `<skeptic_review_meta_folder>`'s next free index. A meta `FAIL` re-dispatches the skeptic with C2.2's revision sentence under C2.2's `>= 5` cap, counted within one drive. A meta `PASS` commits with `<commit_call> --unit review_plan_file --plan <skeptic_review_path> --extra <skeptic_review_meta_folder> --flip C2g`, ticks `C2m` alone, runs the unit loop's row `C2.4` with no per-unit review step and one `review_item` commit per finding, then ticks `C2f`.
- Every `` `skeptic-reviewer.questions` `` item parks, ungraded, as `## Review questions — every one parks` → **Commit, then ask.** states: on `FAIL`, C2.3's call with no `--flip` and a push first; on `PASS`, no commit. `C2g` stays `[ ]`, and the question file carries that section's origin and `Review park:` line, raised by the driver so the watcher relaunches the driver once it is answered.
- A resumed drive finds a pending answer as **A resumed session.** does and re-dispatches `skeptic-reviewer` with that section's Phase C2 form ending in ` Park answer: <question_file> + <answer_file>.`, advancing no meta iteration. Its return is read as C2.1's. One exception: a `PASS` from it while git tracks `<skeptic_review_path>` (the `FAIL` route's committed index) means only that the answer added no finding. It goes on to C2.2 over that index as a `FAIL` would, or parks again when it carries questions, and is never read as a clean pass. A `PASS` that leaves an index git does not track fails.
- A `blocker`, or the cap, parks the run, and its answer reaches the reviewer's next dispatch on a `context_notes:` line.
- The engine session therefore enters at Phase E with `C2f` resolved.

**Where this task stops.** Prose only, in the plugin layer. These belong to other tasks; do not edit their files:
- the graph: Task 1;
- Override G's `C2g` / `C2m` bullet in `plugin/instructions/plan_orchestration_instructions_autonomous.md`: Task 3;
- the check that holds these headings to one block and the driver's tokens to the `## Setup` table: Task 9;
- the developer documents under `docs/`: Tasks 16 and 17.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` → `### C2.1 Generate the skeptic review`, `### C2.2 Meta-review the skeptic review`, `### C2.4 Fix loop`, and `## Phase C — Review plan implementation`'s driver paragraph
- `plugin/docs/AUTONOMOUS_FLOW.md` → the routing row *"Routing of the planning loop: next node, counter, cap, escalation payload"*

**Work:**

- [ ] `### C2.1`: replace the fenced heartbeat block with an inline heartbeat, in `### A2.1 Generate the architecture review`'s form: the sentence ends `then dispatch `skeptic-reviewer`. Heartbeat: `[C2 · skeptic-review · iter 0] → skeptic-reviewer  (#<total_dispatches>)`.` The dispatch block below it is then the heading's only fenced block. Change no character inside the dispatch block.
- [ ] `### C2.2` step 1: move the dispatch block's fence and its five lines to column 0, with whitespace-only changes, as `### B.2 Meta-review the review plan` step 1 has it. Change no other character of the section.
- [ ] `### C2.4`: after its last paragraph, add one paragraph, in the shape of `### B.3 Commit the review file`'s closing driver paragraph, stating each bullet of **What the driver does** above, opening *"On the opt-in script-driven planning path no session runs this phase:"* and closing *"Off that path, this phase runs as written above."*. Cite sections by heading, never by line.
- [ ] `## Phase C`'s driver paragraph: replace *"The engine session therefore enters at Phase C2 with `C` resolved."* with a sentence saying the driver then walks Phase C2 (`## Phase C2 — Adversarial skeptic review of the implemented branch`). Leave the rest of the paragraph unchanged.
- [ ] `plugin/docs/AUTONOMOUS_FLOW.md`: the row's *"That path covers planning, Phase A, the implemented-branch reviews and Phases B and C"* gains Phase C2; after the `flows/task_branch_review.graph.json` clause add *"then walks `flows/task_skeptic_review.graph.json` — the skeptic review, its meta-review on `FAIL` and the fix loop over row `C2.4`"*; and the closing citation list gains `## Phase C2 — Adversarial skeptic review of the implemented branch`.

**Verification:**

- Under `### C2.1 Generate the skeptic review` exactly two lines start with three backticks, and under `### C2.2 Meta-review the skeptic review` exactly two; each pair encloses that heading's dispatch block.
- `git diff` of the C2.2 block is whitespace-only.
- `grep -n "task_skeptic_review" plugin/instructions/plan_orchestration_instructions_core.md plugin/docs/AUTONOMOUS_FLOW.md` finds the new paragraph and the row.
- `grep -n "enters at Phase C2" plugin/instructions/plan_orchestration_instructions_core.md` finds nothing.

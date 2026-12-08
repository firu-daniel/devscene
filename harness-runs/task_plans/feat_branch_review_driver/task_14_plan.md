### Task 14 — Write the review-question park when a loop drive stops at `<review_ask>`

**Goal:** `host/loop_exits.py` → `act_on_loop_exit` writes a review-question park when a loop drive stops at `<review_ask>`. The park is the clarification file the user answers: every `branch-reviewer` question, ungraded and verbatim, under the core's origin and its `Review park:` line. Escalations at any of the generator's dispatch nodes now name the review as their unit, and a pause or budget stop pending at `answer` names the reviewer's dispatch as its next step.

**The park, restated.** The engine session's review park (`plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` → **Commit, then ask.**; `plan_orchestration_instructions_autonomous.md` → **A review question.**) has three parts:
- the origin, `Phase B review questions` — `ReviewGenerator.questions_origin`, Task 15's value;
- the line `Review park: <index path>`, the index repo-relative;
- one `## Q<k> — <the item's first line>` section per item, carrying the rest of the item verbatim.

The planning fork's Override 2(a) (`plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 2`) keeps a pair naming that origin away from `task-plan-writer`. The driver's `Raised by:` suffix, ` (script-driven planning)`, makes the watcher relaunch the driver once it is answered. The driver's park keeps all three parts, in that order, after the title and `Raised by:` lines `run_records.write_park` already writes.

**Depends on:**
- Task 7: `REVIEW_ASK_BINDING`, `ANSWER_NODE`, `REVISE_NODE`, `META_NODE` and `ReviewGenerator.questions_origin`.
- Task 6: `records/review_park.py` → `REVIEW_PARK_PREFIX = "Review park: "`.
- Task 13: `host/loop_run.py` → `LoopOutcome.review_questions: tuple[str, ...]`, the last `branch-reviewer` return's questions.

**Where this task stops.**
- This task writes the park. The `commit_questions` commit and the push before it are graph nodes (Tasks 1 and 7).
- Its answer is read by Task 11's entry and Task 13's wiring.
- The static check holding the origin and `Review park:` literals to the core is Task 17's.
- Every other exit keeps its behaviour and text.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py`
- `devscene-flow-host/tests/test_loop_exits.py`

**Work:**

- [ ] An `Interrupt` whose `binding` is `REVIEW_ASK_BINDING`, on a row whose generator has `questions_origin`, parks:
  - raised by `<flow> <interrupt.node>`, titled `questions_origin`;
  - its body is `REVIEW_PARK_PREFIX + <rendered index>`, a blank line, then one `## Q<k> — <first line>` section per `outcome.review_questions` item. Render them as `host/run_exits.py`'s ask park does — the rest of the item, leading blank lines dropped, as the section's body. Reuse its heading and body forms rather than retyping them where they are importable;
  - with no captured questions the body after the `Review park:` line is a new `Final` sentence naming the reviewer and saying its questions were not captured.

  It observes `LOOP_REVIEW_QUESTIONS_PROBLEM` (`"A reviewer's questions parked the run driver"`) under `FLOW_EFFICIENCY` at the parked cost, and is `park`. The same binding on a row with no `questions_origin` is a `ValueError`. An `Interrupt` at a function node with any other binding keeps today's function-failure park.
- [ ] A `Stop` at `GENERATE_NODE`, `ANSWER_NODE`, `REVISE_NODE` or `META_NODE` on a row with a generator names `generator.label` as its unit, with the same reasons and quotes as today's `generate` stop. `UnitAnswers` then keeps its answered pair for the reviewer's next dispatch. A `Halt("pause")` or budget stop whose `pending_nodes` is `(ANSWER_NODE,)` takes `LOOP_GENERATE_NEXT_STEP`, as one pending at `generate` does.
- [ ] Restate the module docstring's rule bullets for all three changes. Its *"any other `Interrupt` is a `ValueError`"* sentence now names the review-question binding as the one other interrupt.
- [ ] `tests/test_loop_exits.py`, with a row carrying a generator with `questions_origin` planted in the test, and outcomes built by hand as the existing cases build them:
  - a `<review_ask>` interrupt with two questions writes one question file whose whole text is asserted literally — title, `Raised by: task_branch_review questions_push (script-driven planning)`, the `Review park:` line, and both `## Q` sections — and returns `park`;
  - the not-captured body;
  - a `cap` stop at `meta` naming the review's label;
  - a pause pending at `answer` taking the generate next step;
  - the same binding on `ARCHITECTURE_ROW` raising `ValueError`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_exits.py` passes, the existing cases unchanged.
- The written question file's first line contains `Phase B review questions`, and it carries the `Review park:` line exactly once.

**Deviations from plan:**
- **Assumption:** the plan names no observation evidence; the park reuses `run_exits.ASK_EVIDENCE` (`branch-reviewer at questions_push`). Reversible: one constant.
- **Assumption:** with no captured questions the body carries no `## Q` section, so `run_records.write_park` inserts its `## Q1 — Phase B review questions` heading ahead of the `Review park:` line; the line still appears once and `review_park_pairs` matches it anywhere in the file. Reversible: the body could open its own `## Q1` instead.

### Task 10 — Hold the skeptic row's park literals and its revision and answer prompts to the core and `skeptic-reviewer`

**Goal:** `devscene-flow-host/tests/test_review_literals.py` holds the skeptic row's strings to the plugin documents that own them, as it holds the branch review row's, so the driver's park and prompts can never drift from what the orchestrated path and the reviewer read.

**Depends on:** Task 8, which declares `host/loop_rows.py` → `SKEPTIC_REVIEW_ROW` with `generator.questions_origin == "Phase C2 review questions"` and `generator.review_noun == "skeptic-review"`, its index `<skeptic_review_path>` and its findings folder `<skeptic_review_findings_dir>`.

**The four agreements, for the skeptic row.** Each owner is read once from this checkout as read-only input, and each agreement also runs on an in-memory copy with the literal changed by one character, as the file does today:
1. `SKEPTIC_REVIEW_ROW.generator.questions_origin` occurs backticked in `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks`, and in `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 2 — resumability` → (a)'s sentence that keeps such a pair away from every writer dispatch.
2. `REVIEW_PARK_PREFIX` + `<skeptic_review_path>` occurs in the core's same section.
3. `host/loop_templates/review_revision.md`, rendered with `review_noun` `skeptic-review`, `index_path` `<skeptic_review_path>`, `findings_dir` `<skeptic_review_findings_dir>` and `findings_file` `<findings_file>`, occurs in the core's `### C2.2 Meta-review the skeptic review`.
4. `host/loop_templates/review_answers.md`, rendered the same way with `park_pairs` `<question_file> + <answer_file>`, equals the fenced line under `plugin/agents/skeptic-reviewer.md` → **Re-dispatch with answers.**; its text before ` Park answer:` is a line of the core's `## Review questions` answer block; and `PARK_ANSWER_CONSUMED_PREFIX` occurs in that agent paragraph.

**Where this task stops.** The test only. A mismatch it finds is fixed in the copy that drifted, never in the test; these belong to other tasks: the row (Task 8), the core (Task 2). The templates themselves are unchanged.

### Targets

- `devscene-flow-host/tests/test_review_literals.py`

**Work:**

- [ ] Parameterise the four agreements over the two rows — `CODE_REVIEW_ROW` with the branch-reviewer owner, the B.2 heading and the code-review render values; `SKEPTIC_REVIEW_ROW` with `plugin/agents/skeptic-reviewer.md`, the C2.2 heading and the render values above — keeping each agreement's helper and its failure messages, now naming the row.
- [ ] Read `plugin/agents/skeptic-reviewer.md` among the owners; keep the one-character-change and missing-heading cases running for both rows.
- [ ] Update the module docstring: the rule names both rows and the four agreements per row.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_literals.py` passes, with a case per agreement per row.

**Deviations from plan:** Agreement 2 specified `REVIEW_PARK_PREFIX` + `<skeptic_review_path>` occurring in the core's `## Review questions — every one parks`; the core states the line once for both rows as `` `Review park: <index path>` — the index's repo-relative `<code_review_path>` or `<skeptic_review_path>` ``, so that literal never occurs. Implemented as: `REVIEW_PARK_PREFIX + "<index path>"` occurs on a line of that section which also names the row's index placeholder, with a one-character mutation case for each half per row (`code-2-core`, `code-2-core-index`, `skeptic-2-core`, `skeptic-2-core-index`).

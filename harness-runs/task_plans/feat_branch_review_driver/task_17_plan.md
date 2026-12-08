### Task 17 — Hold the driver's review-park literals and answer prompts to the core and `branch-reviewer`

**Goal:** The driver now states, in host code and package data, four things the plugin corpus already states. Each must stay byte-equal to its owner. This new suite holds them, as `harness-runs/lessons.md` → *"When a change makes agent definitions state one rule in two places, … ships the static check that holds the two aligned"* asks. Without it, an edit to one side would silently break one of three routes:
- the planning fork's Override 2(a), which keeps a pair naming `Phase B review questions` away from `task-plan-writer`;
- the core's lookup of `Review park: <index path>`;
- the reviewer's reading of its own re-dispatch.

**What each copy is held to.**
1. `CODE_REVIEW_ROW.generator.questions_origin` (`host/loop_rows.py`, Task 15), `Phase B review questions`. It must occur backticked in `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks`. It must also occur in `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 2` → (a)'s exclusion sentence.
2. `records/review_park.py` → `REVIEW_PARK_PREFIX` (`Review park: `, Task 6). `REVIEW_PARK_PREFIX + "<index path>"` must occur in the core's same section.
3. `host/loop_templates/review_revision.md` (Task 10), rendered with `review_noun` `code-review`, `index_path` `<code_review_path>`, `findings_dir` `<code_review_findings_dir>` and `findings_file` `<findings_file>`. It must occur in the core's `### B.2 Meta-review the review plan`.
4. `host/loop_templates/review_answers.md` (Task 10), rendered the same way with `park_pairs` `<question_file> + <answer_file>`. It must equal the fenced line under `plugin/agents/branch-reviewer.md` → **Re-dispatch with answers.** Its text before ` Park answer:` must occur as a line of the core's `## Review questions` answer block. `records/review_park.py` → `PARK_ANSWER_CONSUMED_PREFIX` must occur in that `branch-reviewer.md` paragraph.

**Depends on:**
- Task 6, for `REVIEW_PARK_PREFIX` and `PARK_ANSWER_CONSUMED_PREFIX`.
- Task 10, for the two templates and `loop_template` / `render_loop_template`.
- Task 15, for `CODE_REVIEW_ROW`.

**Where this task stops.** It reads fixed files and edits none of them. A mismatch is fixed in the copy that drifted, in the task that owns it, never here. It reads a fixed set of files, not a tree, so it owes no `treeGuards` entry (`plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 8).

### Targets

- `devscene-flow-host/tests/test_review_literals.py` (new)

**Work:**

- [ ] Open with the module docstring *"The rule this file exists to enforce"*, stating the four agreements above. Mark it a source guard — the last resort `.claude/context/conventions.md` → `## The testing bar` permits, since no behavioural test starts a session that reads the corpus. Add *"Deliberately not covered"*: whether a live reviewer follows the route.
- [ ] Read each owner document once, by repo-relative path from the repository root, as `tests/core_agreement.py` reads the core. Slice each named section from its heading to the next heading of the same or a higher level. A heading that is not found fails its case by name.
- [ ] One test function per agreement, 1 to 4, each asserting the exact substring or line and naming both files in its failure message.
- [ ] For each agreement, one more case runs the same check on an in-memory copy of the owner text with that literal changed by one character, and asserts the check rejects it, so no case passes vacuously.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_literals.py` passes.
- `git status` shows no file under `plugin/` changed by this task.

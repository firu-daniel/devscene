### Task 11 — Make `ui-tests-plan-reviewer` save its file on every review

**Goal:** The UI-test-plan reviewer saves `review_<n>.md` on every review it completes and names it on `PASS` too. A dispatch with no plan to review returns `blocker`, because nothing was reviewed.

**Depends on:** Task 5 — `plugin/instructions/review_files.md`: `## The saving rule`, `## A file with no finding`.

**Why the missing plan is a `blocker`.** A `PASS` now always carries a saved file, and the planning graph allows this agent `PASS`, `FAIL` and `blocker` only. The walker dispatches no reviewer after the writer's `no_ui` or while the phase is off, so such a dispatch is the caller bug the definition already calls it.

### Targets

- `plugin/agents/ui-tests-plan-reviewer.md`
- `plugin/schemas/ui-tests-plan-reviewer.return.json`
- `plugin/instructions/task_plan_writing_instructions_core.md` — its `### 2. Spawn` and `### 3. Parse` steps of `## UI-test-plan write loop` only.

**Work:**

- [ ] `ui-tests-plan-reviewer.md`, the opening skip paragraph, the `ui_test_index` row and `## Process` step 0: with no index on disk, write no file, grade nothing, and return `blocker` naming the absent index. The absent index is still never a Must Fix.
- [ ] `## Invocation contract` and `## Output contract`: a file is saved on every review, by `review_files.md` → `## The saving rule`. *"If there is no finding at all"* now saves the flat clean file of `## A file with no finding` under the heading `# UI-test plan review — iteration {iteration}`. The two other cases keep their file. The verdict pointer to `plan_review_rounds.md` → `## The verdict` stays.
- [ ] `### Return fields` and the schema together: `findings_file` on `PASS` and `FAIL`, required on both; `must_fix_count` `FAIL` only, at least 1; `blocker` covers a missing plan and an unreadable cited path. Drop *"or no plan to review; any advisory findings file is not returned"* from the `PASS` description.
- [ ] `task_plan_writing_instructions_core.md`: step 2's parenthesis says the reviewer creates the folder itself and saves a file every time, by pointer, keeping the instruction not to `mkdir -p`. Step 3 keeps passing `<findings_file>` to the walker on `FAIL` only, and says the `PASS` file is not passed: no loop acts on it.

**Verification:**

- `git grep -nE "must not touch disk|do not save a file|only when (it|you) (has|have) findings to write" -- plugin/agents/ui-tests-plan-reviewer.md plugin/instructions/task_plan_writing_instructions_core.md` returns no hit.
- The definition's frontmatter `description:` does not claim a `PASS` for an absent plan.
- The schema's three outcomes are unchanged.

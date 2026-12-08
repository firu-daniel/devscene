### Task 15 — Declare `CODE_REVIEW_ROW` for the `task_branch_review` flow

**Goal:** Declare the branch review row's `LoopRow` once, in `host/loop_rows.py`, from the unit loop's row `C` (`plugin/instructions/unit_loop_core.md` → `## Substitution table`) and the core's Phase B dispatch blocks. Key it by its flow in `LOOP_ROWS`.

**Depends on:**
- Task 4: `records/ledger.py` → `BRANCH_REVIEW_ENTRIES = ("Bg", "Bm")` and `CODE_REVIEW_ENTRY = "C"`.
- Task 7: `host/entry_loop.py` → `MetaReview(agent, step, entry, folder, tokens)` and `ReviewGenerator`'s `phase`, `meta`, `questions_origin` and `review_noun` fields.

**The values, restated from their owners.**
- The paths come from `plugin/instructions/plan_orchestration_instructions_core.md` → `## Setup` step 2's table:
  - `<story_path>` = `<state_dir>/story_plans/<branch>_story_plan.md`
  - `<task_prompt_path>` = `<state_dir>/task_prompts/<branch>_task_prompt.md`
  - `<per_task_findings_root>` = `<state_dir>/task_plan_point_reviews/<branch>_task_plan/`
  - `<code_review_path>` = `<state_dir>/code_reviews/<branch>_code_review.md`
  - `<code_review_findings_dir>` = `<state_dir>/code_reviews/<branch>_code_review/`
  - `<review_plan_review_folder>` = `<state_dir>/review_plan_reviews/<branch>/`
- Row `C`: readiness index `<code_review_path>`; entry token `**Finding K**`. The detail file is `<code_review_findings_dir>finding_<K>.md`, its folder following the index's round suffix — the index's path less `.md`. The heading is the index's `### K. <title>` line. The commit unit is `review_item`, and the review first line is `Review the in-progress review item.` The heartbeat label is `Item <N>`. With per-unit review off (Override F) the findings folder is `None`.
- The heartbeat steps are `review-plan` (`[B · review-plan · iter 0] → branch-reviewer`) and `meta-review`. The review-park origin is `Phase B review questions`.

**Where this task stops.** It declares data. These belong to other tasks:
- the row in `PHASE_TABLES`: Task 19;
- core agreement — whose check 17 holds every token template here to the core's `## Setup` cell, and its check 7 the meta cap: Task 16;
- the literal checks on `questions_origin` and `review_noun`: Task 17.

The module may import only `host/entry_loop.py` and `records/ledger.py`, never `host/phases.py`, which imports it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_rows.py`

**Work:**

- [ ] Add `BRANCH_REVIEW_FLOW: Final = "task_branch_review"`, `_CODE_REVIEW_INDEX = "{state_dir}/code_reviews/{branch}_code_review.md"`, `_CODE_REVIEW_FINDINGS = "{state_dir}/code_reviews/{branch}_code_review/"` and `_REVIEW_PLAN_REVIEWS = "{state_dir}/review_plan_reviews/{branch}/"`.
- [ ] Add `CODE_REVIEW_ROW` with these fields:
  - `row="C"`, `index=_CODE_REVIEW_INDEX`, `detail_file=_CODE_REVIEW_FINDINGS + "finding_{k}.md"`;
  - `word="Finding"`, `heading_in_index=True`, `commit_unit="review_item"`, `findings_folder=None`;
  - `review_first_line="Review the in-progress review item."`, `unit_label="Item {n}"`;
  - `ledger_entry=CODE_REVIEW_ENTRY`.

  Its `generator=ReviewGenerator(…)`:
  - `agent="branch-reviewer"`, `step="review-plan"`, `label="the code review"`, `review_entry=BRANCH_REVIEW_ENTRIES[0]`;
  - `tokens=(("story_path", _STORY_PATH), ("task_prompt_path", "{state_dir}/task_prompts/{branch}_task_prompt.md"), ("per_task_findings_root", "{state_dir}/task_plan_point_reviews/{branch}_task_plan/"), ("code_review_path", _CODE_REVIEW_INDEX), ("code_review_findings_dir", _CODE_REVIEW_FINDINGS))`;
  - `phase="B"`, `questions_origin="Phase B review questions"`, `review_noun="code-review"`;
  - `meta=MetaReview(agent="review-plan-reviewer", step="meta-review", entry=BRANCH_REVIEW_ENTRIES[1], folder=_REVIEW_PLAN_REVIEWS, tokens=(("code_review_path", _CODE_REVIEW_INDEX), ("code_review_findings_dir", _CODE_REVIEW_FINDINGS), ("story_path", _STORY_PATH), ("review_plan_review_folder", _REVIEW_PLAN_REVIEWS)))`.
- [ ] `LOOP_ROWS` gains `BRANCH_REVIEW_FLOW: CODE_REVIEW_ROW` after the architecture row. Restate the module docstring's first rule sentence to name row `C` and the meta-review's tokens.

**Verification:**

- The unit's type check, `commands.typecheck`, reports no failure naming `host/loop_rows.py`.
- `LOOP_ROWS` keys are `task_implementation`, `task_parity_review`, `task_architecture_review`, `task_branch_review`, in that order.
- Each template written back — `{state_dir}` as `<state_dir>`, `{branch}` as `<branch>` — is byte-identical to its `## Setup` cell above. Task 16's check 17 then holds this.

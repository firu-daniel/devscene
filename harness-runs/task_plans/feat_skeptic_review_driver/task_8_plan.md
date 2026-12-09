### Task 8 — Declare `SKEPTIC_REVIEW_ROW` for the `task_skeptic_review` flow

**Goal:** `devscene-flow-host/src/devscene_flow_host/host/loop_rows.py` declares Phase C2's `LoopRow` from `plugin/instructions/unit_loop_core.md` → `## Substitution table` row `C2.4`, and `LOOP_ROWS` maps the flow `task_skeptic_review` to it. From then on `host/engine_run.py` → `_ROW_RUNNERS` and its resolved check cover the flow, but no drive reaches it until Task 14 adds its `PHASE_TABLES` row.

**Depends on:**
- Task 4: `records/ledger.py` → `SKEPTIC_REVIEW_ENTRIES = ("C2g", "C2m", "C2f")`, the generating, meta-review and fix entries.
- Task 6: `host/entry_loop.py` → `ReviewGenerator.verdicts`, `True` for a meta-reviewed reviewer returning `PASS` / `FAIL`.

**The row.** Each path template restates a row of `plugin/instructions/plan_orchestration_instructions_core.md` → `## Setup` step 2's table, with `<state_dir>` and `<branch>` written `{state_dir}` and `{branch}`; Task 9's check 17 holds them to that table.
- `SKEPTIC_REVIEW_FLOW: Final = "task_skeptic_review"`.
- `row="C2"`, so the heartbeats read `[C2 · …]`; `index` `{state_dir}/skeptic_reviews/{branch}_skeptic_review.md` (`<skeptic_review_path>`); `detail_file` the findings folder `{state_dir}/skeptic_reviews/{branch}_skeptic_review/` (`<skeptic_review_findings_dir>`) plus `finding_{k}.md`; `word="Finding"`, `heading_in_index=True`, `commit_unit="review_item"`, `findings_folder=None` (no per-unit review), `review_first_line="Review the in-progress review item."`, `unit_label="Item {n}"`, `ledger_entry=SKEPTIC_REVIEW_ENTRIES[2]`.
- `generator=ReviewGenerator(agent="skeptic-reviewer", step="skeptic-review", label="the skeptic review", review_entry=SKEPTIC_REVIEW_ENTRIES[0], tokens=…, meta=…, questions_origin="Phase C2 review questions", review_noun="skeptic-review", verdicts=True)`, `phase` left `""` so it is the row, `C2`. `tokens`, each `(name, template)`: `story_path`, `task_prompt_path`, `code_review_path`, `skeptic_review_path`, `skeptic_review_findings_dir` — every `<…>` C2.1's dispatch block names.
- `meta=MetaReview(agent="review-plan-reviewer", step="meta-review", entry=SKEPTIC_REVIEW_ENTRIES[1], folder="{state_dir}/skeptic_review_plan_reviews/{branch}/" (<skeptic_review_meta_folder>), tokens=(skeptic_review_path, skeptic_review_findings_dir, story_path, skeptic_review_meta_folder))` — every `<…>` C2.2's block names but `<meta_review_index>`, which the builder resolves.
- Reuse the module's existing `_STORY_PATH` and `_CODE_REVIEW_INDEX`; add private `Final` templates for the three new paths, as the other rows do.

**What these values do downstream.** `questions_origin` is the park's title and must stay byte-equal to the core's `Phase C2 review questions` (Task 10 holds it). `review_noun` renders `host/loop_templates/review_revision.md` and `review_answers.md` into C2.2's revision sentence and `skeptic-reviewer.md`'s answer prompt (Task 10 holds those too).

**Where this task stops.** One row and its table entry. These belong to other tasks; do not edit their files:
- the phase table row: Task 14 (`host/phases.py`);
- the agreement and literal checks: Tasks 9 and 10.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_rows.py`

**Work:**

- [ ] Add `SKEPTIC_REVIEW_FLOW` beside the other flow names and `SKEPTIC_REVIEW_ROW` after `CODE_REVIEW_ROW`, exactly as **The row** states, importing `SKEPTIC_REVIEW_ENTRIES` from `records/ledger.py`.
- [ ] Add `SKEPTIC_REVIEW_FLOW: SKEPTIC_REVIEW_ROW` as `LOOP_ROWS`' last entry.
- [ ] Update the module docstring: the rows now include `C2.4`, and the skeptic generator's tokens and its meta-review's carry the core's `## Setup` paths named above.

**Verification:**

- This task adds no test of its own: the row is data, held by Task 9's agreement checks, Task 10's literal checks and Task 13's end-to-end drive. The unit's type check covers the module.
- Each template, with `{state_dir}` and `{branch}` written back as `<state_dir>` and `<branch>`, equals its row's `Path` cell in the core's `## Setup` step 2 table, read by eye against `grep -n "skeptic_review\|story_path\|task_prompt_path\|code_review_path" plugin/instructions/plan_orchestration_instructions_core.md`.
- `grep -n "SKEPTIC_REVIEW_FLOW: SKEPTIC_REVIEW_ROW" devscene-flow-host/src/devscene_flow_host/host/loop_rows.py` prints one line.

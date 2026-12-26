"""The state-directory names of a branch's run artifacts, shared by the `host` steps that write or
route on them and by `devscene-run-report`'s run-summary readers.

The rule: each name here has one owner, this module, and every other module imports it from here; a
`host` module that used to define one imports it under the same public name, except `TASK_PROMPT`,
which was renamed when it moved here. A per-branch path is composed with
`.format(state_dir=…, branch=…)` over a `{state_dir}`/`{branch}` template, or from a
directory name with the branch's file name built inline. `QA_REVIEW_FOLDER` is round 1's folder;
round `n` ≥ 2 appends `_<n>`. No bash reader of these names exists to read them as, except
`DOCS_CHECKLIST`'s: each value is the path
`plugin/instructions/plan_orchestration_instructions_core.md` → `## Setup` names, as its
first `host` owner held it, except `DOCS_TARGETS`, `DOCS_NEEDS_REVIEW` and `DOCS_REVIEWS`, which are
the paths `plugin/instructions/docs_phase_instructions.md` names, and `LESSONS_PATH` and
`PLAN_REVISIONS_FOLDER`, which are the paths `plugin/agents/user-review-fix-plan-writer.md` names,
and `REVIEW_FIX_PLAN` and `FIX_ITEM_REVIEWS`, which are the paths
`plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup` names. `REVIEW_FIX_PLAN`
has no extension: the index adds `.md`, a finding's file `/finding_<K>.md`; its `{suffix}` is
`records/review_rounds.py` → `round_suffix`'s value. `FIX_ITEM_REVIEWS` is one folder for every
round. `DOCS_CHECKLIST` and `DOCS_PARITY_GAPS` are the paths
`plugin/instructions/docs_orchestration_instructions_autonomous.md` names, and the first alone has a
bash reader, `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_run_ledger_state`.
`TASK_PROMPT`, `TASK_PLANS_FOLDER`, `TASK_PLAN_REVIEWS`, `PARITY_PLAN_REVIEWS`,
`ARCHITECTURE_PLAN_REVIEWS` and `UI_TEST_PLAN_REVIEWS` are the paths
`plugin/instructions/task_plan_writing_instructions_core.md` names.
`DOCS_NEEDS_REVIEW`, `DOCS_PARITY_GAPS`, `DOCS_REVIEWS` and `LESSONS_PATH` are shared by every
branch, so they carry no `{branch}`. `SCRATCH_DIRECTORY` is none of those paths: it is a directory
name under the state directory, shared by every branch, whose contents git ignores.
`SESSION_OBSERVATIONS` lies in it: the session of a task run typed in a terminal writes it, and
`records/session_notes.py` reads it.
`RUN_LOGS_DIRECTORY` is a directory name under the main checkout's state directory, where
`cli/templates/scripts/autonomous-watcher.sh` → `LOGS_DIR` puts a headless run's log.

Deliberately not covered:
- A name read or written by one module alone, which stays in that module (`host/loop_rows.py` →
  `_PARITY_FINDINGS`, `_SKEPTIC_META` and the rest).
- Reading any of these files: the reader that needs one.
"""

from typing import Final

from devscene_flow_host.records.review_rounds import REVIEWS_DIRECTORY

OBSERVATIONS_DIRECTORY: Final = "improvement_observations"
CLARIFICATION_DIGEST_DIRECTORY: Final = "clarification_digests"
STATISTICS_DIRECTORY: Final = "branch_statistics"
STATISTICS_FILENAME: Final = "statistics.md"
SCRATCH_DIRECTORY: Final = "scratch"
RUN_LOGS_DIRECTORY: Final = "autonomous_logs"
SESSION_OBSERVATIONS: Final = (
    "{state_dir}/" + SCRATCH_DIRECTORY + "/session_observations/{branch}.md"
)

TASK_PROMPT: Final = "{state_dir}/task_prompts/{branch}_task_prompt.md"
STORY_PATH: Final = "{state_dir}/story_plans/{branch}_story_plan.md"
TASK_PLAN_PATH: Final = "{state_dir}/task_plans/{branch}/task_{k}_plan.md"
TASK_PLANS_FOLDER: Final = "{state_dir}/task_plans/{branch}/"
TASK_PLAN_REVIEWS: Final = "{state_dir}/task_plan_reviews/{branch}/"
PARITY_PLAN_REVIEWS: Final = "{state_dir}/business_parity_reviews/{branch}/"
ARCHITECTURE_PLAN_REVIEWS: Final = "{state_dir}/architecture_reviews/{branch}/"
UI_TEST_PLAN_REVIEWS: Final = "{state_dir}/ui_test_plan_reviews/{branch}/"
PARITY_INDEX: Final = "{state_dir}/business_parity_branch_reviews/{branch}_parity_review.md"
ARCH_INDEX: Final = "{state_dir}/architecture_branch_reviews/{branch}_arch_review.md"
CODE_REVIEW_INDEX: Final = "{state_dir}/code_reviews/{branch}_code_review.md"
SKEPTIC_INDEX: Final = "{state_dir}/skeptic_reviews/{branch}_skeptic_review.md"
REVIEW_PLAN_REVIEWS: Final = "{state_dir}/review_plan_reviews/{branch}/"
UI_TEST_FILES_TEMPLATE: Final = "{state_dir}/ui_test_plans/{branch}/"
UI_TEST_INDEX: Final = "{state_dir}/ui_test_plans/{branch}_ui_test_plan.md"
QA_REVIEW_FOLDER: Final = "{state_dir}/qa_reviews/{branch}_qa_review"
DOCS_TARGETS: Final = "{state_dir}/docs_catalog/{branch}_doc_targets.md"
DOCS_CHECKLIST: Final = "{state_dir}/docs_catalog/{branch}_docs.md"
DOCS_NEEDS_REVIEW: Final = "{state_dir}/docs_catalog/needs_review.md"
DOCS_PARITY_GAPS: Final = "{state_dir}/docs_catalog/parity_gaps.md"
DOCS_REVIEWS: Final = "{state_dir}/docs_catalog/reviews"
LESSONS_PATH: Final = "{state_dir}/lessons.md"
PLAN_REVISIONS_FOLDER: Final = "{state_dir}/plan_revisions/{branch}/"
REVIEW_FIX_PLAN: Final = "{state_dir}/" + REVIEWS_DIRECTORY + "/{branch}_fix_plan{suffix}"
FIX_ITEM_REVIEWS: Final = "{state_dir}/user_review_fix_plan_point_reviews/{branch}_fix_plan/"

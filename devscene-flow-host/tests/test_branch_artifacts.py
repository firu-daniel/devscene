"""The rule this file exists to enforce: each state-directory name a `host` module uses is the
`records/branch_artifacts.py` object, and each keeps its value, `DOCS_TARGETS` with them;
`LESSONS_PATH` and
`PLAN_REVISIONS_FOLDER` are the paths `plugin/agents/user-review-fix-plan-writer.md` names;
`REVIEW_FIX_PLAN` and `FIX_ITEM_REVIEWS` are the paths
`plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup` names, and
`fix_item_row`'s paths are built from them with their placeholders kept; `SCRATCH_DIRECTORY` is the
state directory's `scratch`; `QA_REVIEW_INDEX_FILENAME` is a test round's merged index;
`TASK_PROMPT`, the task files' folder and the four plan review folders are the paths
`plugin/instructions/task_plan_writing_instructions_core.md` names.

Every expected value is a literal written from the rule, never taken from the output of the code
under test.

Deliberately not covered:
- A name a `host` module builds inline rather than importing: only the names moved into
  `records/branch_artifacts.py` (and `records/test_fix_plans.py` → `TASK_GATE_KEY`) are checked.
"""

import pytest

from devscene_flow_host.host import (
    clarification_digest_step,
    closing_observations,
    gate_rounds,
    loop_rows,
    observations,
    run_exits,
    statistics_step,
)
from devscene_flow_host.host.fix_item_row import fix_item_row
from devscene_flow_host.records import branch_artifacts, test_fix_plans


def test_each_moved_host_name_is_the_records_object() -> None:
    assert observations.OBSERVATIONS_DIRECTORY is branch_artifacts.OBSERVATIONS_DIRECTORY
    assert (
        clarification_digest_step.CLARIFICATION_DIGEST_DIRECTORY
        is branch_artifacts.CLARIFICATION_DIGEST_DIRECTORY
    )
    assert statistics_step.STATISTICS_DIRECTORY is branch_artifacts.STATISTICS_DIRECTORY
    assert statistics_step.STATISTICS_FILENAME is branch_artifacts.STATISTICS_FILENAME
    assert run_exits.UI_TEST_FILES_TEMPLATE is branch_artifacts.UI_TEST_FILES_TEMPLATE
    assert loop_rows.TASK_ROW.index is branch_artifacts.STORY_PATH
    assert loop_rows.TASK_ROW.detail_file == branch_artifacts.TASK_PLAN_PATH
    assert loop_rows.PARITY_ROW.index is branch_artifacts.PARITY_INDEX
    assert loop_rows.ARCHITECTURE_ROW.index is branch_artifacts.ARCH_INDEX
    assert loop_rows.CODE_REVIEW_ROW.index is branch_artifacts.CODE_REVIEW_INDEX
    assert loop_rows.SKEPTIC_REVIEW_ROW.index is branch_artifacts.SKEPTIC_INDEX
    generator = loop_rows.CODE_REVIEW_ROW.generator
    assert generator is not None and generator.meta is not None
    assert generator.meta.folder is branch_artifacts.REVIEW_PLAN_REVIEWS
    assert gate_rounds.TASK_GATE_KEY is test_fix_plans.TASK_GATE_KEY


def test_the_moved_names_keep_their_values() -> None:
    assert (
        branch_artifacts.OBSERVATIONS_DIRECTORY,
        branch_artifacts.CLARIFICATION_DIGEST_DIRECTORY,
        branch_artifacts.STATISTICS_DIRECTORY,
        branch_artifacts.STATISTICS_FILENAME,
        branch_artifacts.STORY_PATH,
        branch_artifacts.TASK_PLAN_PATH,
        branch_artifacts.REVIEW_PLAN_REVIEWS,
        branch_artifacts.UI_TEST_FILES_TEMPLATE,
    ) == (
        "improvement_observations",
        "clarification_digests",
        "branch_statistics",
        "statistics.md",
        "{state_dir}/story_plans/{branch}_story_plan.md",
        "{state_dir}/task_plans/{branch}/task_{k}_plan.md",
        "{state_dir}/review_plan_reviews/{branch}/",
        "{state_dir}/ui_test_plans/{branch}/",
    )


def test_docs_targets_is_the_docs_phase_target_list_path() -> None:
    assert branch_artifacts.DOCS_TARGETS == "{state_dir}/docs_catalog/{branch}_doc_targets.md"


def test_the_scratch_directory_keeps_its_name() -> None:
    assert branch_artifacts.SCRATCH_DIRECTORY == "scratch"


def test_the_merged_index_of_a_test_round_keeps_its_name() -> None:
    assert branch_artifacts.QA_REVIEW_INDEX_FILENAME == "qa_review_0.md"


def test_the_lessons_and_the_plan_revisions_are_the_fix_plan_writers_paths() -> None:
    assert branch_artifacts.LESSONS_PATH == "{state_dir}/lessons.md"
    assert branch_artifacts.PLAN_REVISIONS_FOLDER == "{state_dir}/plan_revisions/{branch}/"


def test_the_fix_plan_and_its_item_reviews_are_the_user_review_flows_paths() -> None:
    assert branch_artifacts.REVIEW_FIX_PLAN == "{state_dir}/user_reviews/{branch}_fix_plan{suffix}"
    assert branch_artifacts.FIX_ITEM_REVIEWS == (
        "{state_dir}/user_review_fix_plan_point_reviews/{branch}_fix_plan/"
    )


def test_the_task_prompt_is_the_planning_cores_path() -> None:
    assert branch_artifacts.TASK_PROMPT == "{state_dir}/task_prompts/{branch}_task_prompt.md"


def test_the_plan_folders_are_the_planning_cores_paths() -> None:
    assert branch_artifacts.TASK_PLANS_FOLDER == "{state_dir}/task_plans/{branch}/"
    assert branch_artifacts.TASK_PLAN_REVIEWS == "{state_dir}/task_plan_reviews/{branch}/"
    assert branch_artifacts.PARITY_PLAN_REVIEWS == "{state_dir}/business_parity_reviews/{branch}/"
    assert (
        branch_artifacts.ARCHITECTURE_PLAN_REVIEWS == "{state_dir}/architecture_reviews/{branch}/"
    )
    assert branch_artifacts.UI_TEST_PLAN_REVIEWS == "{state_dir}/ui_test_plan_reviews/{branch}/"


def test_the_closing_observations_hold_the_four_review_folder_objects() -> None:
    folders = closing_observations.PLAN_REVIEW_FOLDERS
    assert len(folders) == 4
    assert (
        folders["the plan's business parity review"] is branch_artifacts.PARITY_PLAN_REVIEWS
        and folders["the plan's architecture review"] is branch_artifacts.ARCHITECTURE_PLAN_REVIEWS
        and folders["the plan review"] is branch_artifacts.TASK_PLAN_REVIEWS
        and folders["the UI-test plan review"] is branch_artifacts.UI_TEST_PLAN_REVIEWS
    )


@pytest.mark.parametrize(
    ("number", "index", "detail_file"),
    [
        (
            1,
            "{state_dir}/user_reviews/{branch}_fix_plan.md",
            "{state_dir}/user_reviews/{branch}_fix_plan/finding_{k}.md",
        ),
        (
            2,
            "{state_dir}/user_reviews/{branch}_fix_plan_2.md",
            "{state_dir}/user_reviews/{branch}_fix_plan_2/finding_{k}.md",
        ),
    ],
)
def test_the_fix_rows_paths_keep_their_text(number: int, index: str, detail_file: str) -> None:
    row = fix_item_row(number)
    assert (row.index, row.detail_file, row.findings_folder) == (
        index,
        detail_file,
        "{state_dir}/user_review_fix_plan_point_reviews/{branch}_fix_plan/item_{k}/",
    )

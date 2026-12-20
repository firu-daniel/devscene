"""The rule this file exists to enforce: each state-directory name a `host` module uses is the
`records/branch_artifacts.py` object, and each keeps its value; `DOCS_TARGETS`, which no `host`
module uses, is the path `plugin/instructions/docs_phase_instructions.md` names; `LESSONS_PATH` and
`PLAN_REVISIONS_FOLDER` are the paths `plugin/agents/user-review-fix-plan-writer.md` names.

Every expected value is a literal written from the rule, never taken from the output of the code
under test.

Deliberately not covered:
- A name a `host` module builds inline rather than importing: only the names moved into
  `records/branch_artifacts.py` (and `records/test_fix_plans.py` → `TASK_GATE_KEY`) are checked.
"""

from devscene_flow_host.host import (
    clarification_digest_step,
    gate_rounds,
    loop_rows,
    observations,
    run_exits,
    statistics_step,
)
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


def test_the_lessons_and_the_plan_revisions_are_the_fix_plan_writers_paths() -> None:
    assert branch_artifacts.LESSONS_PATH == "{state_dir}/lessons.md"
    assert branch_artifacts.PLAN_REVISIONS_FOLDER == "{state_dir}/plan_revisions/{branch}/"

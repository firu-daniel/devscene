"""The rule this file exists to enforce: a phase row's graph file is `<flows>/<flow>.graph.json`,
`table_graph_files` gives every row's `(flow, path)` in table order, `owning_phase` finds the row
owning a ledger id or `None`, and `first_open_entry` gives the first entry whose mark is `" "`,
skipping `x` and `-`, or `None` when every entry is resolved. The task engine's table is the
planning row, the implementation row, which owns `A` alone, the parity-review row, owning `A1.5g`
and `A1.5f`, the architecture-review row, owning `A2g` and `A2f`, the branch-review row,
owning `Bg`, `Bm` and `C`, the skeptic-review row, owning `C2g`, `C2m` and `C2f`, the
interactive-tests row, owning `E` alone, the row of its fixes, owning no entry, the Run gates row,
owning `G` alone, the docs-survey row,
owning `Dd` alone, the statistics row, owning `Ds` alone, the observations row, owning `Do` alone,
the clarification-digest row, owning `Dc` alone, then the run-complete row, owning `D` alone, so
the screen's `P0` alone has no row.
The user-review engine's table is the fix-planning row, owning `R1` and `R2`, the fix row, owning
`R3` alone, the UI-test plan row, owning `RU` alone, the round's interactive-tests row, owning
`R4` alone, the row of its fixes, owning no entry, the round's Run gates row, owning `RG` alone,
the round's docs row, owning `R5d` alone, the round's statistics row, owning `R5s` alone,
the round's observations row, owning `R5o` alone, the round's clarification-digest row, owning
`R5c` alone, then the round's completion row, owning `R5` alone, so the screen's `R0` alone has
no row.
`SETUP_TABLES` keys the same engines as `PHASE_TABLES`, the task engine's one setup row
being `task_setup` and the user-review engine's `user_review_setup`, and a setup row's
graph file is listed ahead of the table's when the two are joined. The `docs` engine comes last,
with the one phase row `docs_catalog_documents`, owning no entry, and the one setup row
`docs_catalog_setup`.

Every path and entry is planted literally; every expected value is written from the rules in the
task plan, never taken from the output of the code under test.

Deliberately not covered:
- The table's agreement with the ledger template and the graphs: `tests/test_core_agreement.py`
  → check 15 `phase-table`.
"""

from pathlib import Path

from devscene_flow_host.host.phases import (
    ARCHITECTURE_REVIEW_PHASE,
    BRANCH_REVIEW_PHASE,
    ENGINES,
    IMPLEMENTATION_PHASE,
    PARITY_REVIEW_PHASE,
    PHASE_TABLES,
    PLANNING_PHASE,
    REVIEW_COMPLETE_PHASE,
    REVIEW_DIGEST_PHASE,
    REVIEW_DOCS_PHASE,
    REVIEW_OBSERVATIONS_PHASE,
    REVIEW_RUN_GATES_PHASE,
    REVIEW_STATISTICS_PHASE,
    SETUP_FLOWS,
    SETUP_TABLES,
    SKEPTIC_REVIEW_PHASE,
    Phase,
    first_open_entry,
    graph_file,
    owning_phase,
    table_graph_files,
)
from devscene_flow_host.records.ledger import LedgerEntry

_FLOWS = Path("/repo/scripts/flows")


def test_a_rows_graph_file_is_its_flow_with_the_graph_suffix() -> None:
    assert graph_file(_FLOWS, PLANNING_PHASE) == Path(
        "/repo/scripts/flows/task_plan_writing.graph.json"
    )


def test_the_task_table_is_its_fourteen_rows_in_order() -> None:
    assert PHASE_TABLES["task"] == (
        Phase("task_plan_writing", ("P1", "P2", "P3"), "[plan-drive] "),
        Phase("task_implementation", ("A",), "[impl-drive] "),
        Phase("task_parity_review", ("A1.5g", "A1.5f"), "[parity-drive] "),
        Phase("task_architecture_review", ("A2g", "A2f"), "[arch-drive] "),
        Phase("task_branch_review", ("Bg", "Bm", "C"), "[review-drive] "),
        Phase("task_skeptic_review", ("C2g", "C2m", "C2f"), "[skeptic-drive] "),
        Phase("task_interactive_tests", ("E",), "[tests-drive] "),
        Phase("task_interactive_test_fixes", (), "[testfixes-drive] "),
        Phase("task_run_gates", ("G",), "[gates-drive] "),
        Phase("task_docs_survey", ("Dd",), "[docs-drive] "),
        Phase("task_branch_statistics", ("Ds",), "[stats-drive] "),
        Phase("task_improvement_observations", ("Do",), "[obs-drive] "),
        Phase("task_clarification_digest", ("Dc",), "[digest-drive] "),
        Phase("task_run_complete", ("D",), "[complete-drive] "),
    )


def test_the_task_tables_graph_files_are_every_row_in_order() -> None:
    assert table_graph_files(_FLOWS, PHASE_TABLES["task"]) == (
        ("task_plan_writing", Path("/repo/scripts/flows/task_plan_writing.graph.json")),
        ("task_implementation", Path("/repo/scripts/flows/task_implementation.graph.json")),
        ("task_parity_review", Path("/repo/scripts/flows/task_parity_review.graph.json")),
        (
            "task_architecture_review",
            Path("/repo/scripts/flows/task_architecture_review.graph.json"),
        ),
        ("task_branch_review", Path("/repo/scripts/flows/task_branch_review.graph.json")),
        ("task_skeptic_review", Path("/repo/scripts/flows/task_skeptic_review.graph.json")),
        ("task_interactive_tests", Path("/repo/scripts/flows/task_interactive_tests.graph.json")),
        (
            "task_interactive_test_fixes",
            Path("/repo/scripts/flows/task_interactive_test_fixes.graph.json"),
        ),
        ("task_run_gates", Path("/repo/scripts/flows/task_run_gates.graph.json")),
        ("task_docs_survey", Path("/repo/scripts/flows/task_docs_survey.graph.json")),
        ("task_branch_statistics", Path("/repo/scripts/flows/task_branch_statistics.graph.json")),
        (
            "task_improvement_observations",
            Path("/repo/scripts/flows/task_improvement_observations.graph.json"),
        ),
        (
            "task_clarification_digest",
            Path("/repo/scripts/flows/task_clarification_digest.graph.json"),
        ),
        ("task_run_complete", Path("/repo/scripts/flows/task_run_complete.graph.json")),
    )


def test_the_task_engines_setup_row_is_task_setup() -> None:
    assert SETUP_TABLES["task"] == (Phase("task_setup", (), "[setup-drive] "),)


def test_the_engines_are_task_user_review_and_docs_in_order() -> None:
    assert ENGINES == ("task", "user_review", "docs")


def test_the_docs_engine_has_one_setup_row_and_one_phase_row_owning_no_entry() -> None:
    assert PHASE_TABLES["docs"] == (Phase("docs_catalog_documents", (), "[catalog-drive] "),)
    assert SETUP_TABLES["docs"] == (Phase("docs_catalog_setup", (), "[setup-drive] "),)
    assert table_graph_files(_FLOWS, SETUP_TABLES["docs"] + PHASE_TABLES["docs"]) == (
        ("docs_catalog_setup", Path("/repo/scripts/flows/docs_catalog_setup.graph.json")),
        ("docs_catalog_documents", Path("/repo/scripts/flows/docs_catalog_documents.graph.json")),
    )


def test_the_user_review_engine_has_one_setup_row_then_its_eleven_rows_in_order() -> None:
    assert PHASE_TABLES["user_review"] == (
        Phase("user_review_fix_planning", ("R1", "R2"), "[fixplan-drive] "),
        Phase("user_review_fixes", ("R3",), "[fixes-drive] "),
        Phase("user_review_ui_test_plan", ("RU",), "[uitests-drive] "),
        Phase("user_review_interactive_tests", ("R4",), "[roundtests-drive] "),
        Phase("user_review_interactive_test_fixes", (), "[roundtestfixes-drive] "),
        Phase("user_review_run_gates", ("RG",), "[roundgates-drive] "),
        Phase("user_review_docs_survey", ("R5d",), "[rounddocs-drive] "),
        Phase("user_review_branch_statistics", ("R5s",), "[roundstats-drive] "),
        Phase("user_review_improvement_observations", ("R5o",), "[roundobs-drive] "),
        Phase("user_review_clarification_digest", ("R5c",), "[rounddigest-drive] "),
        Phase("user_review_run_complete", ("R5",), "[roundcomplete-drive] "),
    )
    assert SETUP_TABLES["user_review"] == (Phase("user_review_setup", (), "[setup-drive] "),)


def test_the_round_run_gates_row_owns_rg() -> None:
    assert REVIEW_RUN_GATES_PHASE == Phase("user_review_run_gates", ("RG",), "[roundgates-drive] ")
    assert owning_phase(PHASE_TABLES["user_review"], "RG") == REVIEW_RUN_GATES_PHASE


def test_the_round_docs_row_owns_r5d() -> None:
    assert REVIEW_DOCS_PHASE == Phase("user_review_docs_survey", ("R5d",), "[rounddocs-drive] ")
    assert owning_phase(PHASE_TABLES["user_review"], "R5d") == REVIEW_DOCS_PHASE


def test_the_round_statistics_row_owns_r5s() -> None:
    assert REVIEW_STATISTICS_PHASE == Phase(
        "user_review_branch_statistics", ("R5s",), "[roundstats-drive] "
    )
    assert owning_phase(PHASE_TABLES["user_review"], "R5s") == REVIEW_STATISTICS_PHASE


def test_the_round_observations_row_owns_r5o() -> None:
    assert REVIEW_OBSERVATIONS_PHASE == Phase(
        "user_review_improvement_observations", ("R5o",), "[roundobs-drive] "
    )
    assert owning_phase(PHASE_TABLES["user_review"], "R5o") == REVIEW_OBSERVATIONS_PHASE


def test_the_round_clarification_digest_row_owns_r5c() -> None:
    assert REVIEW_DIGEST_PHASE == Phase(
        "user_review_clarification_digest", ("R5c",), "[rounddigest-drive] "
    )
    assert owning_phase(PHASE_TABLES["user_review"], "R5c") == REVIEW_DIGEST_PHASE


def test_the_round_completion_row_owns_r5() -> None:
    assert REVIEW_COMPLETE_PHASE == Phase(
        "user_review_run_complete", ("R5",), "[roundcomplete-drive] "
    )
    assert owning_phase(PHASE_TABLES["user_review"], "R5") == REVIEW_COMPLETE_PHASE


def test_the_user_review_engines_graph_files_end_with_the_round_completion() -> None:
    assert table_graph_files(_FLOWS, PHASE_TABLES["user_review"]) == (
        (
            "user_review_fix_planning",
            Path("/repo/scripts/flows/user_review_fix_planning.graph.json"),
        ),
        ("user_review_fixes", Path("/repo/scripts/flows/user_review_fixes.graph.json")),
        (
            "user_review_ui_test_plan",
            Path("/repo/scripts/flows/user_review_ui_test_plan.graph.json"),
        ),
        (
            "user_review_interactive_tests",
            Path("/repo/scripts/flows/user_review_interactive_tests.graph.json"),
        ),
        (
            "user_review_interactive_test_fixes",
            Path("/repo/scripts/flows/user_review_interactive_test_fixes.graph.json"),
        ),
        ("user_review_run_gates", Path("/repo/scripts/flows/user_review_run_gates.graph.json")),
        (
            "user_review_docs_survey",
            Path("/repo/scripts/flows/user_review_docs_survey.graph.json"),
        ),
        (
            "user_review_branch_statistics",
            Path("/repo/scripts/flows/user_review_branch_statistics.graph.json"),
        ),
        (
            "user_review_improvement_observations",
            Path("/repo/scripts/flows/user_review_improvement_observations.graph.json"),
        ),
        (
            "user_review_clarification_digest",
            Path("/repo/scripts/flows/user_review_clarification_digest.graph.json"),
        ),
        (
            "user_review_run_complete",
            Path("/repo/scripts/flows/user_review_run_complete.graph.json"),
        ),
    )


def test_the_screens_r0_alone_has_no_row_in_the_user_review_table() -> None:
    template = ("R0", "R1", "R2", "R3", "RU", "R4", "RG", "R5d", "R5s", "R5o", "R5c", "R5")

    assert [i for i in template if owning_phase(PHASE_TABLES["user_review"], i) is None] == ["R0"]


def test_the_setup_tables_hold_the_phase_tables_engines() -> None:
    assert set(SETUP_TABLES) == set(PHASE_TABLES)


def test_the_setup_flows_are_every_setup_rows_flow() -> None:
    assert SETUP_FLOWS == frozenset({"task_setup", "user_review_setup", "docs_catalog_setup"})


def test_setup_then_table_lists_the_setup_graph_first() -> None:
    assert table_graph_files(_FLOWS, SETUP_TABLES["task"] + PHASE_TABLES["task"]) == (
        ("task_setup", Path("/repo/scripts/flows/task_setup.graph.json")),
        ("task_plan_writing", Path("/repo/scripts/flows/task_plan_writing.graph.json")),
        ("task_implementation", Path("/repo/scripts/flows/task_implementation.graph.json")),
        ("task_parity_review", Path("/repo/scripts/flows/task_parity_review.graph.json")),
        (
            "task_architecture_review",
            Path("/repo/scripts/flows/task_architecture_review.graph.json"),
        ),
        ("task_branch_review", Path("/repo/scripts/flows/task_branch_review.graph.json")),
        ("task_skeptic_review", Path("/repo/scripts/flows/task_skeptic_review.graph.json")),
        ("task_interactive_tests", Path("/repo/scripts/flows/task_interactive_tests.graph.json")),
        (
            "task_interactive_test_fixes",
            Path("/repo/scripts/flows/task_interactive_test_fixes.graph.json"),
        ),
        ("task_run_gates", Path("/repo/scripts/flows/task_run_gates.graph.json")),
        ("task_docs_survey", Path("/repo/scripts/flows/task_docs_survey.graph.json")),
        ("task_branch_statistics", Path("/repo/scripts/flows/task_branch_statistics.graph.json")),
        (
            "task_improvement_observations",
            Path("/repo/scripts/flows/task_improvement_observations.graph.json"),
        ),
        (
            "task_clarification_digest",
            Path("/repo/scripts/flows/task_clarification_digest.graph.json"),
        ),
        ("task_run_complete", Path("/repo/scripts/flows/task_run_complete.graph.json")),
    )


def test_the_planning_row_owns_p2() -> None:
    assert owning_phase(PHASE_TABLES["task"], "P2") == PLANNING_PHASE


def test_the_implementation_row_owns_a() -> None:
    assert owning_phase(PHASE_TABLES["task"], "A") == IMPLEMENTATION_PHASE


def test_the_implementation_row_owns_a_and_nothing_else() -> None:
    assert IMPLEMENTATION_PHASE == Phase("task_implementation", ("A",), "[impl-drive] ")


def test_the_parity_review_row_owns_a1_5g_and_a1_5f() -> None:
    assert owning_phase(PHASE_TABLES["task"], "A1.5g") == PARITY_REVIEW_PHASE
    assert owning_phase(PHASE_TABLES["task"], "A1.5f") == PARITY_REVIEW_PHASE


def test_the_architecture_review_row_owns_a2g_and_a2f() -> None:
    assert owning_phase(PHASE_TABLES["task"], "A2g") == ARCHITECTURE_REVIEW_PHASE
    assert owning_phase(PHASE_TABLES["task"], "A2f") == ARCHITECTURE_REVIEW_PHASE


def test_the_branch_review_row_owns_bg_bm_and_c_and_nothing_else() -> None:
    assert BRANCH_REVIEW_PHASE == Phase("task_branch_review", ("Bg", "Bm", "C"), "[review-drive] ")
    assert owning_phase(PHASE_TABLES["task"], "Bg") == BRANCH_REVIEW_PHASE
    assert owning_phase(PHASE_TABLES["task"], "Bm") == BRANCH_REVIEW_PHASE
    assert owning_phase(PHASE_TABLES["task"], "C") == BRANCH_REVIEW_PHASE


def test_the_skeptic_review_row_owns_c2g_c2m_and_c2f() -> None:
    assert owning_phase(PHASE_TABLES["task"], "C2g") == SKEPTIC_REVIEW_PHASE
    assert owning_phase(PHASE_TABLES["task"], "C2m") == SKEPTIC_REVIEW_PHASE
    assert owning_phase(PHASE_TABLES["task"], "C2f") == SKEPTIC_REVIEW_PHASE


def test_the_run_gates_row_owns_g() -> None:
    assert owning_phase(PHASE_TABLES["task"], "G") == Phase(
        "task_run_gates", ("G",), "[gates-drive] "
    )


def test_the_docs_survey_row_owns_dd() -> None:
    assert owning_phase(PHASE_TABLES["task"], "Dd") == Phase(
        "task_docs_survey", ("Dd",), "[docs-drive] "
    )


def test_the_statistics_row_owns_ds() -> None:
    assert owning_phase(PHASE_TABLES["task"], "Ds") == Phase(
        "task_branch_statistics", ("Ds",), "[stats-drive] "
    )


def test_the_observations_row_owns_do() -> None:
    assert owning_phase(PHASE_TABLES["task"], "Do") == Phase(
        "task_improvement_observations", ("Do",), "[obs-drive] "
    )


def test_the_clarification_digest_row_owns_dc() -> None:
    assert owning_phase(PHASE_TABLES["task"], "Dc") == Phase(
        "task_clarification_digest", ("Dc",), "[digest-drive] "
    )


def test_the_run_complete_row_owns_d() -> None:
    assert owning_phase(PHASE_TABLES["task"], "D") == Phase(
        "task_run_complete", ("D",), "[complete-drive] "
    )


def test_the_screens_p0_alone_has_no_row_in_the_task_table() -> None:
    template = (
        *("P0", "P1", "P2", "P3", "A", "A1.5g", "A1.5f", "A2g", "A2f", "Bg", "Bm", "C"),
        *("C2g", "C2m", "C2f", "E", "G", "Dd", "Ds", "Do", "Dc", "D"),
    )

    assert [i for i in template if owning_phase(PHASE_TABLES["task"], i) is None] == ["P0"]


def test_an_id_no_row_owns_has_no_phase() -> None:
    assert owning_phase(PHASE_TABLES["task"], "P0") is None


def test_every_entry_resolved_has_no_open_entry() -> None:
    entries = (LedgerEntry("P0", "x"), LedgerEntry("P1", "-"), LedgerEntry("P2", "x"))

    assert first_open_entry(entries) is None


def test_the_first_open_entry_follows_the_resolved_ones() -> None:
    entries = (
        LedgerEntry("P0", "x"),
        LedgerEntry("P1", "x"),
        LedgerEntry("P2", " "),
        LedgerEntry("P3", " "),
    )

    assert first_open_entry(entries) == "P2"


def test_a_skipped_entry_is_not_open() -> None:
    entries = (LedgerEntry("P0", "x"), LedgerEntry("P1", "-"), LedgerEntry("P2", " "))

    assert first_open_entry(entries) == "P2"

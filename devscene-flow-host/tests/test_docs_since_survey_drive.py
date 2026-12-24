"""The rule this file exists to enforce: one drive of `host/engine_run.py` → `run_engine` finishes
the docs phase of a task run whose committed target list holds another run's section, and never
hands off at `Dd`.
- The survey gets what the branch's own commits changed since the last earlier survey, or the whole
  branch when that survey's commit is not in the branch's history. With no such change that needs a
  survey, none starts.
- This run's section lands after the others in one commit of the list, which also takes over every
  target they left open. A target both name is listed once, as this survey gave it.
- Every writer, reviewer and revision of a target taken over, and of a document its review reported
  as missed, gets the whole-branch commands; every other document gets the survey's.
- A run whose section already stands after another's goes on at its first open target, unsurveyed.

The planted run, its commit wrapper and its agents are `docs_drive_run.py`'s. Every expected list,
command and commit is a literal written from `plugin/instructions/docs_phase_instructions.md`, never
taken from the output of the code under test; commit ids alone are read from git.

Deliberately not covered:
- Interrupted drives, a survey that fails and a list commit that is refused.
- An earlier section that does not parse: `tests/test_docs_survey_drive.py`.
- Each answer of the check and of the next-target step: `tests/test_docs_survey_step.py` and
  `tests/test_docs_next_target.py`.
"""

import shlex
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest

from docs_drive_run import (
    DD_COMMIT,
    G_SUBJECT,
    GUIDE,
    GUIDE_TARGET,
    INDEX,
    LEDGER,
    LIST,
    LIST_COMMIT,
    LIST_FLIP_CALL,
    LIST_SUBJECT,
    ROUND_1,
    ROUND_2,
    SETUP,
    STATISTICS_CALL,
    STATISTICS_COMMIT,
    DocsDriveRun,
    ledger,
    moved,
    nothing_section,
    review_file,
    reviews,
    section_list,
    since_commands,
    survey_section,
    surveys,
    target,
    whole_branch_commands,
    writes,
)
from round_fixtures import git

_WRITER: Final = "docs-writer"
_REVIEWER: Final = "docs-reviewer"
_STATISTICS: Final = "statistics-plan-writer"

# What an earlier round finished with.
_LOGIN: Final = ("x", "`login` · new · docs/login.md\n  - reason: a new page\n  - hints:\n")
_FAQ: Final = (
    "-",
    "`faq` · update · docs/faq.md\n"
    "  - reason: a question was answered\n"
    "  - hints:\n"
    "  - cause: nothing to correct\n",
)
_USAGE: Final = "`usage` · update · docs/usage.md\n  - reason: a new option\n  - hints: src/b.py\n"
_SETUP_AGAIN: Final = "`setup` · update · docs/setup.md\n  - reason: the flag is gone\n  - hints:\n"
_SETUP_AGAIN_TARGET: Final = target("setup", "update", "docs/setup.md", "the flag is gone", "")
_NOTHING_FOUND: Final[Mapping[str, object]] = {
    "return": {"outcome": "targets_none", "reason": "only names changed"}
}

_DOCUMENTS: Final[Mapping[str, tuple[str, str]]] = {
    "guide": ("docs/guide.md", "# Guide\n\nThe new command.\n"),
    "setup": ("docs/setup.md", "# Setup\n\nThe new flag.\n"),
    "usage": ("docs/usage.md", "# Usage\n\nThe new usage.\n"),
    "api": ("docs/api.md", "# Api\n\nThe new call.\n"),
    "index": ("docs/INDEX.md", "# Index\n\n- setup\n- usage\n- more\n"),
}

_SURVEY_SKIPPED_LINE: Final = "[docs-drive] docs phase: no product-code changes — skipped"
_NOT_SURVEYED_LINE: Final = (
    "[docs-drive] docs phase: no product-code changes since the last survey — not surveyed"
)
_SETUP_TAKEN_OVER_LINE: Final = (
    "[docs-drive] D: docs targets taken over from an earlier survey: setup"
)


def _write(slug: str) -> dict[str, object]:
    return writes(*_DOCUMENTS[slug])


def _commit(subject: str, slug: str, *, last_review: int = 0) -> tuple[str, list[str]]:
    files = [review_file(slug, n) for n in range(last_review + 1)]
    return subject, [_DOCUMENTS[slug][0], LIST, *files]


_GUIDE_COMMIT: Final = _commit("docs: new Guide", "guide")
_SETUP_COMMIT: Final = _commit("docs: update Setup", "setup")
_USAGE_COMMIT: Final = _commit("docs: update Usage", "usage")
_COMMITS: Final = {"guide": _GUIDE_COMMIT, "setup": _SETUP_COMMIT, "usage": _USAGE_COMMIT}


def _run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    survey: Mapping[str, object] | None = None,
    documents: Sequence[str] = (),
    index: bool = False,
) -> DocsDriveRun:
    """`survey` is the survey session's answer; each of `documents` is written once and passes its
    first review."""
    return DocsDriveRun(
        tmp_path,
        monkeypatch,
        writer=[*([] if survey is None else [survey]), *map(_write, documents)],
        reviewer=[reviews(slug) for slug in documents],
        index=index,
    )


def _plant_round(run: DocsDriveRun, *entries: tuple[str, str]) -> str:
    """The commit round 1 surveyed, its list then committed."""
    surveyed = run.commit_id("HEAD")
    run.land({LIST: section_list(survey_section(ROUND_1, surveyed, *entries))}, "plant the list")
    return surveyed


def _change_by_hand(run: DocsDriveRun, path: str = "src/b.py") -> None:
    run.land({path: "by hand\n"}, f"change {path} by hand")


def _commands(run: DocsDriveRun) -> list[tuple[str, ...]]:
    """The `git` lines of each docs session's prompt, in the order the sessions ran."""
    return [
        tuple(line for line in prompt.splitlines() if line.startswith("git "))
        for agent, prompt in zip(run.sessions(), run.prompts(), strict=True)
        if agent != _STATISTICS
    ]


def _output(run: DocsDriveRun, command: str) -> str:
    """What the session that runs `command` in the run copy reads."""
    return git(run.worktree, *shlex.split(command)[1:])


def _assert_ended_well(run: DocsDriveRun) -> None:
    assert run.committed(LEDGER) == ledger(dd="x", ds="x")
    assert run.uncommitted_docs() == []
    assert run.questions() == []


# --- the survey ---------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("survey", "listed", "documents"),
    [
        pytest.param(
            surveys(GUIDE_TARGET), (GUIDE, SETUP), ("guide", "setup"), id="another-target"
        ),
        pytest.param(
            surveys(GUIDE_TARGET, _SETUP_AGAIN_TARGET),
            (GUIDE, _SETUP_AGAIN),
            ("guide", "setup"),
            id="a-target-both-name",
        ),
        pytest.param(_NOTHING_FOUND, (SETUP,), ("setup",), id="the-survey-finds-nothing"),
    ],
)
def test_the_changes_since_are_surveyed_and_the_open_target_is_taken_over(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    survey: Mapping[str, object],
    listed: tuple[str, ...],
    documents: tuple[str, ...],
) -> None:
    run = _run(tmp_path, monkeypatch, survey=survey, documents=documents)
    since = _plant_round(run, _LOGIN, _FAQ, (" ", SETUP))
    _change_by_hand(run)

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [_WRITER, *[_WRITER, _REVIEWER] * len(documents), _STATISTICS]
    assert run.landed() == [
        LIST_COMMIT,
        *(_COMMITS[slug] for slug in documents),
        DD_COMMIT,
        STATISTICS_COMMIT,
    ]
    surveyed = run.commit_of(G_SUBJECT)
    earlier = survey_section(ROUND_1, since, _LOGIN, _FAQ, moved(SETUP))
    assert run.committed(LIST, run.commit_of(LIST_SUBJECT)) == section_list(
        earlier, survey_section("task", surveyed, *((" ", text) for text in listed))
    )
    assert run.committed(LIST) == section_list(
        earlier, survey_section("task", surveyed, *(("x", text) for text in listed))
    )
    names, diff = since_commands(since, surveyed)
    assert run.prompts()[0].startswith("mode: survey\n")
    assert _commands(run)[0] == (names, diff)
    assert _output(run, names).split() == ["src/b.py"]
    assert _SETUP_TAKEN_OVER_LINE in run.lines
    _assert_ended_well(run)


def test_a_survey_that_finds_nothing_with_no_target_to_take_over_ticks_dd_with_the_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, survey=_NOTHING_FOUND)
    since = _plant_round(run, _LOGIN, _FAQ)
    _change_by_hand(run)

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [_WRITER, _STATISTICS]
    assert run.calls() == [LIST_FLIP_CALL, STATISTICS_CALL]
    assert run.landed() == [(LIST_SUBJECT, [LIST, LEDGER]), STATISTICS_COMMIT]
    surveyed = run.commit_of(G_SUBJECT)
    assert _commands(run) == [since_commands(since, surveyed)]
    assert run.committed(LIST) == section_list(
        survey_section(ROUND_1, since, _LOGIN, _FAQ),
        nothing_section(surveyed, "only names changed"),
    )
    assert run.committed(LEDGER, "HEAD~1") == ledger(dd="x", ds=" ")
    _assert_ended_well(run)


def test_after_two_earlier_sections_the_survey_starts_at_the_last_and_takes_from_both(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(
        tmp_path,
        monkeypatch,
        survey=surveys(GUIDE_TARGET),
        documents=("guide", "setup", "usage"),
    )
    first = run.commit_id("HEAD")
    _change_by_hand(run)
    second = run.commit_id("HEAD")
    planted = section_list(
        survey_section(ROUND_1, first, _LOGIN, (" ", SETUP)),
        survey_section(ROUND_2, second, (" ", _USAGE), _FAQ),
    )
    run.land({LIST: planted}, "plant the list")
    _change_by_hand(run, "src/c.py")

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [_WRITER, *[_WRITER, _REVIEWER] * 3, _STATISTICS]
    assert run.landed() == [
        LIST_COMMIT,
        _GUIDE_COMMIT,
        _SETUP_COMMIT,
        _USAGE_COMMIT,
        DD_COMMIT,
        STATISTICS_COMMIT,
    ]
    surveyed = run.commit_of(G_SUBJECT)
    earlier = (
        survey_section(ROUND_1, first, _LOGIN, moved(SETUP)),
        survey_section(ROUND_2, second, moved(_USAGE), _FAQ),
    )
    assert run.committed(LIST, run.commit_of(LIST_SUBJECT)) == section_list(
        *earlier, survey_section("task", surveyed, (" ", GUIDE), (" ", SETUP), (" ", _USAGE))
    )
    assert run.committed(LIST) == section_list(
        *earlier, survey_section("task", surveyed, ("x", GUIDE), ("x", SETUP), ("x", _USAGE))
    )
    names, diff = since_commands(second, surveyed)
    assert _commands(run)[0] == (names, diff)
    assert _output(run, names).split() == ["src/c.py"]
    _assert_ended_well(run)


# --- the range ----------------------------------------------------------------------------------


def test_a_file_changed_only_by_merging_main_is_in_no_survey(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, survey=surveys(GUIDE_TARGET), documents=("guide",))
    since = _plant_round(run, _LOGIN)
    _change_by_hand(run)
    run.merge_main({"src/merged.py": "from main\n"}, "change main")

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [_WRITER, _WRITER, _REVIEWER, _STATISTICS]
    names, diff = since_commands(since, run.commit_of(G_SUBJECT))
    assert _commands(run) == [(names, diff)] * 3
    assert _output(run, names).split() == ["src/b.py"]
    content = _output(run, diff)
    assert "src/b.py" in content
    assert "src/merged.py" not in content
    _assert_ended_well(run)


def test_a_last_surveyed_commit_rewritten_out_of_the_history_gives_the_whole_branch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, survey=surveys(GUIDE_TARGET), documents=("guide",))
    since = run.commit_id("HEAD")
    git(run.worktree, "commit", "-q", "--amend", "-m", "plant the run branch again")
    planted = survey_section(ROUND_1, since, _LOGIN)
    run.land({LIST: section_list(planted)}, "plant the list")
    _change_by_hand(run)

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [_WRITER, _WRITER, _REVIEWER, _STATISTICS]
    surveyed = run.commit_of(G_SUBJECT)
    names, diff = whole_branch_commands(surveyed)
    assert _commands(run) == [(names, diff)] * 3
    assert _output(run, names).split() == ["src/a.py", "src/b.py"]
    assert run.committed(LIST) == section_list(
        planted, survey_section("task", surveyed, ("x", GUIDE))
    )
    _assert_ended_well(run)


# --- no survey needed ---------------------------------------------------------------------------


def test_with_nothing_changed_since_an_open_target_is_written_with_no_survey(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, documents=("setup",))
    since = _plant_round(run, _LOGIN, (" ", SETUP))

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [_WRITER, _REVIEWER, _STATISTICS]
    assert run.landed() == [LIST_COMMIT, _SETUP_COMMIT, DD_COMMIT, STATISTICS_COMMIT]
    surveyed = run.commit_of(G_SUBJECT)
    earlier = survey_section(ROUND_1, since, _LOGIN, moved(SETUP))
    assert run.committed(LIST, run.commit_of(LIST_SUBJECT)) == section_list(
        earlier, survey_section("task", surveyed, (" ", SETUP))
    )
    assert run.committed(LIST) == section_list(
        earlier, survey_section("task", surveyed, ("x", SETUP))
    )
    assert _commands(run) == [whole_branch_commands(surveyed)] * 2
    assert [line for line in run.lines if line in (_NOT_SURVEYED_LINE, _SETUP_TAKEN_OVER_LINE)] == [
        _NOT_SURVEYED_LINE,
        _SETUP_TAKEN_OVER_LINE,
    ]
    _assert_ended_well(run)


@pytest.mark.parametrize("merged", [False, True], ids=["nothing-changed", "only-main-merged"])
def test_with_no_change_and_no_open_target_the_list_is_committed_with_the_tick(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, merged: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    since = _plant_round(run, _LOGIN, _FAQ)
    if merged:
        run.merge_main({"src/merged.py": "from main\n"}, "change main")

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [_STATISTICS]
    assert run.calls() == [LIST_FLIP_CALL, STATISTICS_CALL]
    assert run.landed() == [(LIST_SUBJECT, [LIST, LEDGER]), STATISTICS_COMMIT]
    assert run.committed(LIST) == section_list(
        survey_section(ROUND_1, since, _LOGIN, _FAQ),
        nothing_section(run.commit_of(G_SUBJECT), "no product-code changes"),
    )
    assert run.committed(LEDGER, "HEAD~1") == ledger(dd="x", ds=" ")
    assert _SURVEY_SKIPPED_LINE in run.lines
    _assert_ended_well(run)


def test_an_open_index_taken_over_alone_is_written_and_reviewed_as_a_document(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, documents=("index",), index=True)
    since = _plant_round(run, _LOGIN, (" ", INDEX))

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [_WRITER, _REVIEWER, _STATISTICS]
    assert run.prompts()[0].startswith(
        "mode: update\n"
        "Target: action: update, doc_slug: index, output_path: docs/INDEX.md\n"
        "Reason: documents written in this section\n"
    )
    assert run.landed() == [
        LIST_COMMIT,
        _commit("docs: update Index", "index"),
        DD_COMMIT,
        STATISTICS_COMMIT,
    ]
    surveyed = run.commit_of(G_SUBJECT)
    assert _commands(run) == [whole_branch_commands(surveyed)] * 2
    assert run.committed(LIST) == section_list(
        survey_section(ROUND_1, since, _LOGIN, moved(INDEX)),
        survey_section("task", surveyed, ("x", INDEX)),
    )
    assert run.committed("docs/INDEX.md") == _DOCUMENTS["index"][1]
    _assert_ended_well(run)


# --- the documents ------------------------------------------------------------------------------


def _missed(slug: str, reporter: str) -> tuple[str, str]:
    return (
        "x",
        f"`{slug}` · update · docs/{slug}.md\n"
        f"  - reason: reported as missed by the review of {reporter}\n"
        "  - hints:\n",
    )


def test_each_document_gets_the_commands_its_target_needs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsDriveRun(
        tmp_path,
        monkeypatch,
        writer=[
            surveys(GUIDE_TARGET),
            writes("docs/guide.md", "# Guide\n\nA first text.\n"),
            _write("guide"),
            writes("docs/setup.md", "# Setup\n\nA first text.\n"),
            _write("setup"),
            _write("usage"),
            _write("api"),
            _write("index"),
        ],
        reviewer=[
            reviews("guide", 0, outcome="FAIL", summary="one wrong flag"),
            reviews("guide", 1, missed=["usage"]),
            reviews("setup", 0, outcome="FAIL", summary="one wrong flag"),
            reviews("setup", 1, missed=["api"]),
            reviews("usage"),
            reviews("api"),
        ],
        index=True,
    )
    run.land({"docs/api.md": "# Api\n\nThe old call.\n"}, "plant the api document")
    since = _plant_round(run, (" ", SETUP))
    _change_by_hand(run)

    assert run.drive() == ("handed_off", "done")
    surveyed = run.commit_of(G_SUBJECT)
    recent, whole = since_commands(since, surveyed), whole_branch_commands(surveyed)
    assert run.sessions() == [
        _WRITER,
        *[_WRITER, _REVIEWER] * 6,
        _WRITER,
        _STATISTICS,
    ]
    assert _commands(run) == [
        recent,  # the survey
        *[recent] * 4,  # guide: written, reviewed, revised, reviewed
        *[whole] * 4,  # setup, taken over: the same four
        *[recent] * 2,  # usage, missed by guide's review
        *[whole] * 2,  # api, missed by setup's review
        recent,  # the index
    ]
    assert run.prompts()[3].endswith(f"\nfindings_file: {review_file('guide', 0)}")
    assert run.prompts()[7].endswith(f"\nfindings_file: {review_file('setup', 0)}")
    assert run.landed() == [
        LIST_COMMIT,
        _commit("docs: new Guide", "guide", last_review=1),
        _commit("docs: update Setup", "setup", last_review=1),
        _USAGE_COMMIT,
        _commit("docs: update Api", "api"),
        ("docs: update Index", ["docs/INDEX.md", LIST]),
        DD_COMMIT,
        STATISTICS_COMMIT,
    ]
    assert run.committed(LIST) == section_list(
        survey_section(ROUND_1, since, moved(SETUP)),
        survey_section(
            "task",
            surveyed,
            ("x", GUIDE),
            ("x", SETUP),
            _missed("usage", "guide"),
            _missed("api", "setup"),
            ("x", INDEX),
        ),
    )
    _assert_ended_well(run)


# --- this run's section already after another's -------------------------------------------------


def _as_an_engine_session_writes(text: str) -> str:
    """The same list in the looser layout an agent may leave: blank lines round the entries, and a
    space after an empty `hints:`."""
    return text.replace("- result: targets\n", "- result: targets\n\n").replace(
        "  - hints:\n", "  - hints: \n"
    )


@pytest.mark.parametrize("by_engine_session", [False, True], ids=["driver", "engine-session"])
def test_a_section_after_another_runs_is_continued_at_its_first_open_target(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, by_engine_session: bool
) -> None:
    run = _run(tmp_path, monkeypatch, documents=("usage", "setup"))
    since = run.commit_id("HEAD")
    _change_by_hand(run)
    surveyed = run.commit_id("HEAD")

    def listed(mark: str) -> str:
        text = section_list(
            survey_section(ROUND_1, since, _LOGIN, moved(SETUP)),
            survey_section("task", surveyed, ("x", GUIDE), (mark, _USAGE), (mark, SETUP)),
        )
        return _as_an_engine_session_writes(text) if by_engine_session else text

    run.land({"docs/guide.md": _DOCUMENTS["guide"][1], LIST: listed(" ")}, "plant the guide")
    # A change after the section's own survey, which no document of the section is given.
    _change_by_hand(run, "src/c.py")

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [_WRITER, _REVIEWER, _WRITER, _REVIEWER, _STATISTICS]
    assert run.prompts()[0].startswith(
        "mode: update\nTarget: action: update, doc_slug: usage, output_path: docs/usage.md\n"
    )
    assert _commands(run) == [
        *[since_commands(since, surveyed)] * 2,
        *[whole_branch_commands(surveyed)] * 2,
    ]
    assert run.landed() == [_USAGE_COMMIT, _SETUP_COMMIT, DD_COMMIT, STATISTICS_COMMIT]
    assert run.committed(LIST) == listed("x")
    assert run.committed("docs/guide.md") == _DOCUMENTS["guide"][1]
    _assert_ended_well(run)

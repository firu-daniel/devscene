"""The rule this file exists to enforce: `host/terminal_questions.py` tells the screen script's park
of an unsafe file, which ends a terminal run, from every other open question, which is asked with
the path its answer goes to; retiring an unsafe park keeps its bytes and gives it no answer, so the
screen still refuses the unchanged file and screens an edited one; archiving moves an answered pair
to `answered/` and never overwrites a file there.

Each question is written by its real writer: the unsafe park by the shipped
`prompt-injection-screen.sh`, copied read-only from `cli/templates/scripts/`, the held push by
`park_held_push`, and the rest by `write_park` with the origin its caller passes. Every file is
planted under `tmp_path`, and every expected value is a literal written from the task plan's rules.
A case running the script skips, naming the reason, where `jq` or a SHA-256 tool is missing.

Deliberately not covered:
- Reading an origin and which files count as open: `test_clarifications.py`'s.
- When a run retires, asks or archives: its command's suite.
"""

import asyncio
import json
import shutil
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.end_of_run_step import RAISED_BY
from devscene_flow_host.host.held_push import park_held_push
from devscene_flow_host.host.run_records import write_park
from devscene_flow_host.host.screen_calls import (
    SCREEN_ORIGIN,
    run_park,
    run_plan,
    screen_script_path,
)
from devscene_flow_host.host.setup_run import SCREEN_HALT_BODY, SCREEN_HALT_TITLE
from devscene_flow_host.host.terminal_questions import (
    QuestionToAsk,
    archive_answered,
    questions_to_ask,
    retire_unsafe_parks,
    unsafe_parks,
)

_TEMPLATES: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts"
_CHANNEL: Final = "devscene/clarifications/feat_x"
_CHECKLIST: Final = "devscene/docs_catalog/feat_x_docs.md"
_RUN: Final = ("devscene", "feat_x")

_needs_tools = pytest.mark.skipif(
    shutil.which("jq") is None
    or (shutil.which("sha256sum") is None and shutil.which("shasum") is None),
    reason="the screen script needs jq and sha256sum or shasum",
)


def _plant_unsafe_checklist(root: Path) -> Path:
    """Copies the screen script and its library, and returns the script's path."""
    (root / "scripts" / "lib").mkdir(parents=True)
    for rel in ("prompt-injection-screen.sh", "lib/harness-run-lib.sh"):
        shutil.copyfile(_TEMPLATES / rel, root / "scripts" / rel)
    config = {"defaultBranch": "main", "stateDir": "devscene", "scriptsDir": "scripts"}
    (root / "devscene.config.json").write_text(json.dumps(config), encoding="utf-8")
    (root / _CHECKLIST).parent.mkdir(parents=True)
    (root / _CHECKLIST).write_text("- [ ] a <!-- hidden -->\n", encoding="utf-8")
    return screen_script_path(root)


def _write_unsafe_park(root: Path, script: Path) -> None:
    asyncio.run(run_park(script, root, "feat_x", "docs"))


def _write_halted_screen(root: Path) -> None:
    body = SCREEN_HALT_BODY.format(node="screen", agent="reviewer", reason="no reply")
    write_park(root, *_RUN, raised_by=SCREEN_ORIGIN, title=SCREEN_HALT_TITLE, body=body)


def _write_failed_call(root: Path) -> None:
    write_park(root, *_RUN, raised_by="docs_catalog commit", title="A call failed", body="why\n")


def _asked(n: int) -> QuestionToAsk:
    return QuestionToAsk(
        index=n, question=f"{_CHANNEL}/question_{n}.md", answer=f"{_CHANNEL}/answer_{n}.md"
    )


def _plant(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = root / _CHANNEL / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def _files(root: Path) -> dict[str, str]:
    channel = root / _CHANNEL
    return {
        path.relative_to(channel).as_posix(): path.read_text(encoding="utf-8")
        for path in channel.rglob("*")
        if path.is_file()
    }


# --- which questions are asked -----------------------------------------------------------------


@_needs_tools
def test_an_unsafe_park_ends_the_run_and_a_halted_screen_is_asked(tmp_path: Path) -> None:
    _write_unsafe_park(tmp_path, _plant_unsafe_checklist(tmp_path))
    _write_halted_screen(tmp_path)
    assert [park.question for park in unsafe_parks(tmp_path, *_RUN)] == [
        f"{_CHANNEL}/question_1.md"
    ]
    assert questions_to_ask(tmp_path, *_RUN) == (_asked(2),)


def test_a_held_push_a_failed_call_and_an_end_of_run_question_are_asked_in_order(
    tmp_path: Path,
) -> None:
    # First, since a held push writes no question while another is open.
    park_held_push(
        repo_root=tmp_path,
        state_dir="devscene",
        branch="feat_x",
        paths=(".github/workflows/ci.yml",),
        narrate=lambda line: None,
    )
    _write_failed_call(tmp_path)
    write_park(tmp_path, *_RUN, raised_by=RAISED_BY, title="A check still fails", body="why\n")
    assert unsafe_parks(tmp_path, *_RUN) == ()
    assert questions_to_ask(tmp_path, *_RUN) == (_asked(1), _asked(2), _asked(3))


def test_two_open_questions_come_in_numeric_order_and_an_answered_one_is_not_asked(
    tmp_path: Path,
) -> None:
    _plant(
        tmp_path,
        {"question_10.md": "# b\n", "question_9.md": "# a\n"}
        | {"question_3.md": "# c\n", "answer_3.md": "done\n"},
    )
    assert questions_to_ask(tmp_path, *_RUN) == (_asked(9), _asked(10))


def test_a_run_with_no_question_directory_has_none_and_gets_none(tmp_path: Path) -> None:
    assert unsafe_parks(tmp_path, *_RUN) == ()
    assert questions_to_ask(tmp_path, *_RUN) == ()
    retire_unsafe_parks(tmp_path, *_RUN)
    archive_answered(tmp_path, *_RUN, (1,))
    assert list(tmp_path.iterdir()) == []


# --- retiring an unsafe park -------------------------------------------------------------------


@_needs_tools
def test_a_retired_park_keeps_its_bytes_and_still_refuses_the_unchanged_file(
    tmp_path: Path,
) -> None:
    script = _plant_unsafe_checklist(tmp_path)
    _write_unsafe_park(tmp_path, script)
    _write_failed_call(tmp_path)
    before = _files(tmp_path)
    retire_unsafe_parks(tmp_path, *_RUN)
    assert _files(tmp_path) == {
        "answered/question_1.md": before["question_1.md"],
        "question_2.md": before["question_2.md"],
    }
    assert unsafe_parks(tmp_path, *_RUN) == ()

    assert asyncio.run(run_plan(script, tmp_path, "feat_x", "docs")).summary == "unsafe"
    _write_unsafe_park(tmp_path, script)
    # The re-issue line: the refusal came from the retired park's recorded hash.
    assert "are unchanged since question_1.md parked them" in _files(tmp_path)["question_3.md"]

    (tmp_path / _CHECKLIST).write_text("- [ ] a\n", encoding="utf-8")
    assert asyncio.run(run_plan(script, tmp_path, "feat_x", "docs")).summary == "screen"


def test_an_unsafe_park_whose_name_is_taken_is_left_where_it_is(tmp_path: Path) -> None:
    files = {
        "question_1.md": "# t\n\nRaised by: prompt-injection-reviewer (prompt-injection screen)\n",
        "answered/question_1.md": "kept\n",
    }
    _plant(tmp_path, files)
    retire_unsafe_parks(tmp_path, *_RUN)
    assert _files(tmp_path) == files


# --- archiving an answered pair ----------------------------------------------------------------


def test_only_the_given_pairs_are_archived(tmp_path: Path) -> None:
    _plant(
        tmp_path,
        {"question_1.md": "q1\n", "answer_1.md": "a1\n"}
        | {"question_2.md": "q2\n", "answer_2.md": "a2\n"}
        | {"question_3.md": "q3\n", "answer_3.md": "a3\n"},
    )
    archive_answered(tmp_path, *_RUN, (1, 3))
    assert _files(tmp_path) == {
        "answered/question_1.md": "q1\n",
        "answered/answer_1.md": "a1\n",
        "question_2.md": "q2\n",
        "answer_2.md": "a2\n",
        "answered/question_3.md": "q3\n",
        "answered/answer_3.md": "a3\n",
    }


@pytest.mark.parametrize("left", ["question_1.md", "answer_1.md"])
def test_the_file_left_of_a_half_missing_pair_is_archived(tmp_path: Path, left: str) -> None:
    _plant(tmp_path, {left: "x\n"})
    archive_answered(tmp_path, *_RUN, (1, 2))
    assert _files(tmp_path) == {f"answered/{left}": "x\n"}


def test_an_archiving_cut_short_after_the_question_is_finished(tmp_path: Path) -> None:
    _plant(tmp_path, {"answered/question_1.md": "q\n", "answer_1.md": "a\n"})
    archive_answered(tmp_path, *_RUN, (1,))
    assert _files(tmp_path) == {"answered/question_1.md": "q\n", "answered/answer_1.md": "a\n"}


@pytest.mark.parametrize("taken", ["question_1.md", "answer_1.md"])
def test_a_pair_with_a_name_taken_stays_whole_and_the_next_is_archived(
    tmp_path: Path, taken: str
) -> None:
    first = {"question_1.md": "q1\n", "answer_1.md": "a1\n", f"answered/{taken}": "kept\n"}
    _plant(tmp_path, first | {"question_2.md": "q2\n", "answer_2.md": "a2\n"})
    archive_answered(tmp_path, *_RUN, (1, 2))
    assert _files(tmp_path) == first | {
        "answered/question_2.md": "q2\n",
        "answered/answer_2.md": "a2\n",
    }

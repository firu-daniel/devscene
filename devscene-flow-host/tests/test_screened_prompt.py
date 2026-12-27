"""The rule this file exists to enforce: `require_screened_prompt` passes a task prompt whose bytes
are those of any one of the ledger's `screened:` lines, and raises `PromptEdited` for an edited or a
missing one. `require_screened_round` passes a round whose ledger is the active round's and whose
review files, of every round, and task prompt, where there is one, are screened; otherwise it raises
`PromptEdited` naming the file. `require_screened_fixes` judges the same files up to its own
round's, and lets a later round's review file pass, screened or not.

The files and the ledger are planted under `tmp_path`; every digest is a literal.

Deliberately not covered: a ledger that cannot be read, whose `RecordError` propagates.
"""

from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.screened_prompt import (
    PromptEdited,
    require_screened_fixes,
    require_screened_prompt,
    require_screened_round,
)

_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_REVIEW: Final = "state/user_reviews/feat_x_review.md"
_REVIEW_2: Final = "state/user_reviews/feat_x_review_2.md"
_REVIEW_3: Final = "state/user_reviews/feat_x_review_3.md"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
# The SHA-256 of `abc` and of no bytes.
_ABC: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
_EMPTY: Final = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"


def _write(root: Path, rel: str, data: bytes) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def _plant(tmp_path: Path, prompt: bytes | None, *screened: str) -> None:
    lines = "".join(f"  - screened: {_PROMPT} sha256={sha}\n" for sha in screened)
    _write(tmp_path, _LEDGER, f"# Flow progress\n\n## Planning\n{lines}".encode())
    if prompt is not None:
        _write(tmp_path, _PROMPT, prompt)


def _plant_round(root: Path, number: int, *paths: str) -> None:
    """Each path holding `abc`, all screened in the ledger of round `number`."""
    lines = "".join(f"  - screened: {path} sha256={_ABC}\n" for path in paths)
    header = f"# Flow progress — feat_x   (engine: user_review, round {number})"
    _write(root, _LEDGER, f"{header}\n\n## Fix planning\n{lines}".encode())
    for path in paths:
        _write(root, path, b"abc")


def _refusal(root: Path) -> str:
    with pytest.raises(PromptEdited) as raised:
        require_screened_round(root, "state", "feat_x")
    return str(raised.value)


# --- a task run -----------------------------------------------------------------------------------


def test_the_screened_prompt_passes(tmp_path: Path) -> None:
    _plant(tmp_path, b"abc", _ABC)
    require_screened_prompt(tmp_path, "state", "feat_x")


@pytest.mark.parametrize("prompt", [b"abc", b""], ids=["first", "second"])
def test_either_of_two_screened_versions_passes(tmp_path: Path, prompt: bytes) -> None:
    _plant(tmp_path, prompt, _ABC, _EMPTY)
    require_screened_prompt(tmp_path, "state", "feat_x")


@pytest.mark.parametrize("prompt", [b"abcd", None], ids=["edited", "missing"])
def test_a_prompt_that_was_not_screened_is_refused(tmp_path: Path, prompt: bytes | None) -> None:
    _plant(tmp_path, prompt, _ABC, _EMPTY)
    with pytest.raises(PromptEdited) as raised:
        require_screened_prompt(tmp_path, "state", "feat_x")
    assert str(raised.value) == "the task prompt has changed since it was screened"


# --- a user-review round --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("number", "paths"),
    [(1, (_REVIEW,)), (1, (_PROMPT, _REVIEW)), (2, (_PROMPT, _REVIEW, _REVIEW_2))],
    ids=["no-prompt", "prompt", "round-2"],
)
def test_a_screened_round_passes(tmp_path: Path, number: int, paths: tuple[str, ...]) -> None:
    _plant_round(tmp_path, number, *paths)
    require_screened_round(tmp_path, "state", "feat_x")


def test_a_newer_review_file_is_refused(tmp_path: Path) -> None:
    _plant_round(tmp_path, 2, _REVIEW, _REVIEW_2)
    _write(tmp_path, _REVIEW_3, b"abc")
    assert _refusal(tmp_path) == (
        "the review file state/user_reviews/feat_x_review_3.md is of a round the ledger was not"
        " written for"
    )


@pytest.mark.parametrize(
    "ledger", [None, "# Flow progress — feat_x   (engine: task)\n"], ids=["none", "a-task-runs"]
)
def test_a_round_with_no_ledger_of_its_own_is_refused(tmp_path: Path, ledger: str | None) -> None:
    _write(tmp_path, _REVIEW, b"abc")
    if ledger is not None:
        _write(tmp_path, _LEDGER, ledger.encode())
    assert _refusal(tmp_path) == (
        "the review file state/user_reviews/feat_x_review.md is of a round the ledger was not"
        " written for"
    )


@pytest.mark.parametrize(
    ("paths", "removed", "message"),
    [
        (
            (_REVIEW, _REVIEW_2),
            _REVIEW_2,
            "the review file state/user_reviews/feat_x_review_2.md is missing",
        ),
        ((_REVIEW,), _REVIEW, "the review file state/user_reviews/feat_x_review.md is missing"),
    ],
    ids=["an-older-one-left", "none-left"],
)
def test_a_removed_review_file_of_the_round_is_refused(
    tmp_path: Path, paths: tuple[str, ...], removed: str, message: str
) -> None:
    _plant_round(tmp_path, len(paths), *paths)
    (tmp_path / removed).unlink()
    assert _refusal(tmp_path) == message


@pytest.mark.parametrize(
    ("edited", "message"),
    [
        (
            _REVIEW,
            "the review file state/user_reviews/feat_x_review.md was not screened as it is now",
        ),
        (
            _REVIEW_2,
            "the review file state/user_reviews/feat_x_review_2.md was not screened as it is now",
        ),
        (
            _PROMPT,
            "the task prompt state/task_prompts/feat_x_task_prompt.md was not screened as it is"
            " now",
        ),
    ],
    ids=["round-1", "round-2", "prompt"],
)
def test_an_edited_file_of_round_2_is_refused_until_the_edit_is_undone(
    tmp_path: Path, edited: str, message: str
) -> None:
    _plant_round(tmp_path, 2, _PROMPT, _REVIEW, _REVIEW_2)
    _write(tmp_path, edited, b"abcd")
    assert _refusal(tmp_path) == message
    _write(tmp_path, edited, b"abc")
    require_screened_round(tmp_path, "state", "feat_x")


def test_a_task_prompt_that_came_after_the_screen_is_refused(tmp_path: Path) -> None:
    _plant_round(tmp_path, 1, _REVIEW)
    _write(tmp_path, _PROMPT, b"abc")
    assert _refusal(tmp_path) == (
        "the task prompt state/task_prompts/feat_x_task_prompt.md was not screened as it is now"
    )


# --- a round whose fixes have begun ---------------------------------------------------------------


def _fixes_refusal(root: Path, number: int) -> str:
    with pytest.raises(PromptEdited) as raised:
        require_screened_fixes(root, "state", "feat_x", number)
    return str(raised.value)


@pytest.mark.parametrize("paths", [(_REVIEW,), (_PROMPT, _REVIEW)], ids=["no-prompt", "prompt"])
def test_a_newer_review_file_passes_while_fixing(tmp_path: Path, paths: tuple[str, ...]) -> None:
    _plant_round(tmp_path, 1, *paths)
    require_screened_fixes(tmp_path, "state", "feat_x", 1)
    _write(tmp_path, _REVIEW_2, b"never screened")
    require_screened_fixes(tmp_path, "state", "feat_x", 1)
    _plant_round(tmp_path, 1, *paths, _REVIEW_2)
    require_screened_fixes(tmp_path, "state", "feat_x", 1)


@pytest.mark.parametrize(
    ("number", "removed", "message"),
    [
        (1, _REVIEW, "the review file state/user_reviews/feat_x_review.md is missing"),
        (2, _REVIEW_2, "the review file state/user_reviews/feat_x_review_2.md is missing"),
    ],
    ids=["round-1", "round-2"],
)
def test_the_fixed_rounds_own_review_file_missing_is_refused(
    tmp_path: Path, number: int, removed: str, message: str
) -> None:
    _plant_round(tmp_path, number, _REVIEW, _REVIEW_2, _REVIEW_3)
    (tmp_path / removed).unlink()
    assert _fixes_refusal(tmp_path, number) == message


@pytest.mark.parametrize(
    ("edited", "message"),
    [
        (
            _REVIEW,
            "the review file state/user_reviews/feat_x_review.md was not screened as it is now",
        ),
        (
            _REVIEW_2,
            "the review file state/user_reviews/feat_x_review_2.md was not screened as it is now",
        ),
        (
            _PROMPT,
            "the task prompt state/task_prompts/feat_x_task_prompt.md was not screened as it is"
            " now",
        ),
    ],
    ids=["earlier-round", "own-round", "prompt"],
)
def test_an_edited_file_up_to_the_fixed_round_is_refused(
    tmp_path: Path, edited: str, message: str
) -> None:
    _plant_round(tmp_path, 2, _PROMPT, _REVIEW, _REVIEW_2)
    _write(tmp_path, _REVIEW_3, b"abc")
    _write(tmp_path, edited, b"abcd")
    assert _fixes_refusal(tmp_path, 2) == message

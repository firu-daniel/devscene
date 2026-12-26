"""The rule this file exists to enforce: `require_screened_prompt` passes a task prompt whose bytes
are those of any one of the ledger's `screened:` lines, and raises `PromptEdited` for an edited or a
missing one.

The prompt and the ledger are planted under `tmp_path`; every digest is a literal.

Deliberately not covered: a ledger that cannot be read, whose `RecordError` propagates.
"""

from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.screened_prompt import PromptEdited, require_screened_prompt

_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
# The SHA-256 of `abc` and of no bytes.
_ABC: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
_EMPTY: Final = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"


def _plant(tmp_path: Path, prompt: bytes | None, *screened: str) -> None:
    lines = "".join(f"  - screened: {_PROMPT} sha256={sha}\n" for sha in screened)
    files = {_LEDGER: f"# Flow progress\n\n## Planning\n{lines}".encode()}
    if prompt is not None:
        files[_PROMPT] = prompt
    for rel, data in files.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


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

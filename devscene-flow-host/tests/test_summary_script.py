"""The rule this file exists to enforce: `host/summary_script.py` runs the main checkout's
`<scriptsDir>/run-summary.sh write <branch>`, or `write-round <branch>` or `write-docs <branch>`
when given that verb, in the run copy and reads its answer as the script's header states —
`written: <path>` or `unchanged: <path>` first, then that run's section verbatim, on exit `0`; any
non-zero exit, or exit `0` with neither prefix, is a one-line `SummaryScriptError` naming the verb.

The main checkout is planted under `tmp_path` with a `devscene.config.json` naming `scriptsDir` and
a fake `run-summary.sh` that appends its argv and working directory to a record beside it, then
answers as each case plants. Every expected value is a literal written from the header.

Deliberately not covered:
- The real script and `devscene-run-summary`: their own suites hold them.
- Cancellation and an `OSError` launching `bash`.
"""

import asyncio
import json
import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.summary_script import (
    WRITE_DOCS_VERB,
    WRITE_ROUND_VERB,
    SummaryAnswer,
    SummaryScriptError,
    summary_script_path,
    write_summary,
)

_BRANCH: Final = "feat_x"
_RECORD: Final = "record"


def _plant(tmp_path: Path, stdout: str, stderr: str, rc: int) -> tuple[Path, Path]:
    main = tmp_path / "main"
    (main / "tools").mkdir(parents=True)
    (main / "devscene.config.json").write_text(
        json.dumps({"defaultBranch": "main", "scriptsDir": "tools"}), encoding="utf-8"
    )
    script = main / "tools" / "run-summary.sh"
    script.write_text(
        "#!/usr/bin/env bash\n"
        f'printf "%s\\n" "$*" "$(pwd -P)" >> "$(dirname "$0")/{_RECORD}"\n'
        f"printf '%s' {_quote(stdout)}\n"
        f"printf '%s' {_quote(stderr)} >&2\n"
        f"exit {rc}\n",
        encoding="utf-8",
    )
    script.chmod(0o755)
    worktree = tmp_path / "worktree"
    worktree.mkdir()
    return main, worktree


def _quote(text: str) -> str:
    return "'" + text.replace("'", "'\\''") + "'"


def _run(main: Path, worktree: Path) -> SummaryAnswer:
    return asyncio.run(write_summary(main, worktree, _BRANCH, os.environ))


def _run_round(main: Path, worktree: Path) -> SummaryAnswer:
    return asyncio.run(write_summary(main, worktree, _BRANCH, os.environ, verb=WRITE_ROUND_VERB))


def test_the_script_path_is_the_main_checkouts_scripts_dir(tmp_path: Path) -> None:
    main, _ = _plant(tmp_path, "", "", 0)
    assert summary_script_path(main) == main / "tools" / "run-summary.sh"


def test_a_written_summary_is_read_with_its_section(tmp_path: Path) -> None:
    main, worktree = _plant(
        tmp_path, "written: s/run_summaries/feat_x.md\n## Task run\n- rows: 3\n", "", 0
    )
    assert _run(main, worktree) == SummaryAnswer(
        "s/run_summaries/feat_x.md", True, ("## Task run", "- rows: 3")
    )
    record = (main / "tools" / _RECORD).read_text(encoding="utf-8").splitlines()
    assert record == ["write feat_x", str(worktree.resolve())]


def test_an_unchanged_summary_is_not_written(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "unchanged: s/run_summaries/feat_x.md\n", "", 0)
    assert _run(main, worktree) == SummaryAnswer("s/run_summaries/feat_x.md", False, ())


def test_a_fault_carries_its_stderr_line(tmp_path: Path) -> None:
    main, worktree = _plant(
        tmp_path, "", "run-summary: the flow host is not provisioned (x): run …\n", 2
    )
    with pytest.raises(SummaryScriptError) as raised:
        _run(main, worktree)
    assert str(raised.value) == (
        "run-summary.sh write exited 2: run-summary: the flow host is not provisioned (x): run …"
    )


def test_a_refusal_with_no_stderr_says_no_message(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "", "", 1)
    with pytest.raises(SummaryScriptError) as raised:
        _run(main, worktree)
    assert str(raised.value) == "run-summary.sh write exited 1: no message"


def test_exit_0_with_no_prefix_is_an_error(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "hello\n", "", 0)
    with pytest.raises(SummaryScriptError) as raised:
        _run(main, worktree)
    assert str(raised.value) == "run-summary.sh write exited 0 with no written: or unchanged: line"


def test_a_written_round_summary_is_read_with_its_section(tmp_path: Path) -> None:
    main, worktree = _plant(
        tmp_path, "written: s/run_summaries/feat_x.md\n## User review 2\n- rows: 3\n", "", 0
    )
    assert _run_round(main, worktree) == SummaryAnswer(
        "s/run_summaries/feat_x.md", True, ("## User review 2", "- rows: 3")
    )
    record = (main / "tools" / _RECORD).read_text(encoding="utf-8").splitlines()
    assert record == ["write-round feat_x", str(worktree.resolve())]


def test_an_unchanged_round_summary_is_not_written(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "unchanged: s/run_summaries/feat_x.md\n", "", 0)
    assert _run_round(main, worktree) == SummaryAnswer("s/run_summaries/feat_x.md", False, ())


def test_a_round_fault_names_the_rounds_verb(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "", "run-summary: boom\n", 2)
    with pytest.raises(SummaryScriptError) as raised:
        _run_round(main, worktree)
    assert str(raised.value) == "run-summary.sh write-round exited 2: run-summary: boom"


def test_a_round_answer_with_no_prefix_names_the_rounds_verb(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "hello\n", "", 0)
    with pytest.raises(SummaryScriptError) as raised:
        _run_round(main, worktree)
    assert str(raised.value) == (
        "run-summary.sh write-round exited 0 with no written: or unchanged: line"
    )


def test_a_written_docs_summary_is_read_with_its_section(tmp_path: Path) -> None:
    main, worktree = _plant(
        tmp_path,
        "written: s/run_summaries/feat_x.md\n## Docs catalog run\n- documents: 3\n",
        "",
        0,
    )
    answer = asyncio.run(write_summary(main, worktree, _BRANCH, os.environ, verb=WRITE_DOCS_VERB))
    assert answer == SummaryAnswer(
        "s/run_summaries/feat_x.md", True, ("## Docs catalog run", "- documents: 3")
    )
    record = (main / "tools" / _RECORD).read_text(encoding="utf-8").splitlines()
    assert record == ["write-docs feat_x", str(worktree.resolve())]


def test_a_docs_refusal_names_the_docs_verb(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "", "run-summary: an entry is open\n", 2)
    with pytest.raises(SummaryScriptError) as raised:
        asyncio.run(write_summary(main, worktree, _BRANCH, os.environ, verb=WRITE_DOCS_VERB))
    assert str(raised.value) == (
        "run-summary.sh write-docs exited 2: run-summary: an entry is open"
    )

"""The rule this file exists to enforce: `host/end_of_run_scripts.py` runs the main checkout's
script, never the run copy's, with no argument, in the run copy, with exactly the given
environment; exit `0` passes, another exit is a failure with its output, and a script that could not
be run is a one-line `ScriptNotRunError` naming the script and the cause.

The main checkout and the run copy are planted under `tmp_path` with real bash scripts. Every
expected value is a literal written from the rule.

Deliberately not covered:
- A script that never ends: the watcher's stall watchdog.
"""

import asyncio
import os
import time
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.end_of_run_scripts import ScriptNotRunError, ScriptRun, run_script

_SCRIPT: Final = "tools/check.sh"
_BOUNDED_WAIT_SECONDS: Final = 30.0


def _plant(tmp_path: Path, body: str | None) -> tuple[Path, Path]:
    main = tmp_path / "main"
    worktree = tmp_path / "worktree"
    (main / "tools").mkdir(parents=True)
    worktree.mkdir()
    if body is not None:
        (main / _SCRIPT).write_text(body, encoding="utf-8")
    return main, worktree


def _run(main: Path, worktree: Path, environ: dict[str, str] | None = None) -> ScriptRun:
    return asyncio.run(
        run_script(main, _SCRIPT, worktree, dict(os.environ) if environ is None else environ)
    )


def _cause(main: Path, worktree: Path, environ: dict[str, str] | None = None) -> str:
    with pytest.raises(ScriptNotRunError) as raised:
        _run(main, worktree, environ)
    return str(raised.value)


def test_exit_0_passes_with_no_argument_and_an_empty_stdin(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, 'echo "arguments: $#"\ncat\n')
    assert _run(main, worktree) == ScriptRun(passed=True, exit_code=0, output="arguments: 0\n")


def test_a_failure_carries_both_streams_in_the_order_written(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "echo one\necho two >&2\necho three\nexit 3\n")
    assert _run(main, worktree) == ScriptRun(passed=False, exit_code=3, output="one\ntwo\nthree\n")


def test_output_that_is_not_utf_8_is_replaced(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "printf 'a\\377b'\nexit 1\n")
    assert _run(main, worktree).output == "a\ufffdb"


def test_the_working_directory_is_the_run_copy(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "pwd -P\n")
    assert _run(main, worktree).output == f"{worktree.resolve()}\n"


def test_the_environment_is_exactly_the_one_given(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("END_OF_RUN_LEAK", "leaked")
    main, worktree = _plant(tmp_path, 'echo "${END_OF_RUN_GIVEN-unset} ${END_OF_RUN_LEAK-unset}"\n')
    environ = {"PATH": os.environ["PATH"], "END_OF_RUN_GIVEN": "given"}
    assert _run(main, worktree, environ).output == "given unset\n"


def test_only_the_main_checkouts_script_runs(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "echo main\n")
    (worktree / "tools").mkdir()
    (worktree / _SCRIPT).write_text("echo worktree\ntouch ran\nexit 1\n", encoding="utf-8")
    assert _run(main, worktree) == ScriptRun(passed=True, exit_code=0, output="main\n")
    assert not (worktree / "ran").exists()


_NO_FILE: Final = "tools/check.sh: no readable regular file at that path in the main checkout"


def test_a_missing_script_is_not_run_even_when_the_run_copy_has_one(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, None)
    (worktree / "tools").mkdir()
    (worktree / _SCRIPT).write_text("touch ran\n", encoding="utf-8")
    assert _cause(main, worktree) == _NO_FILE
    assert not (worktree / "ran").exists()


def test_a_directory_at_the_path_is_not_run(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, None)
    (main / _SCRIPT).mkdir()
    assert _cause(main, worktree) == _NO_FILE


@pytest.mark.skipif(os.geteuid() == 0, reason="root reads a file of any mode")
def test_an_unreadable_script_is_not_run(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "exit 0\n")
    (main / _SCRIPT).chmod(0o000)
    assert _cause(main, worktree) == _NO_FILE


def test_bash_that_cannot_be_started_is_named(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "exit 0\n")
    empty = tmp_path / "empty"
    empty.mkdir()
    cause = _cause(main, worktree, {"PATH": str(empty)})
    assert cause.startswith("tools/check.sh: bash could not be started: ")
    assert "\n" not in cause


@pytest.mark.parametrize("code", [126, 127])
def test_exit_126_and_127_are_not_run_and_name_the_last_line(tmp_path: Path, code: int) -> None:
    main, worktree = _plant(
        tmp_path, f'echo first\necho "$0: no such tool" >&2\necho\nexit {code}\n'
    )
    assert _cause(main, worktree) == (
        f"tools/check.sh: exited {code}: tools/check.sh: no such tool"
    )


def test_exit_127_with_no_output_says_no_message(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "exit 127\n")
    assert _cause(main, worktree) == "tools/check.sh: exited 127: no message"


def test_a_script_a_signal_ended_is_not_run(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "kill -9 $$\n")
    assert _cause(main, worktree) == "tools/check.sh: ended by signal 9"


def test_a_cancellation_kills_the_script_and_is_re_raised(tmp_path: Path) -> None:
    main, worktree = _plant(tmp_path, "echo $$ > pid.new\nmv pid.new pid\nexec sleep 600\n")

    def wait_for_pid() -> int:
        deadline = time.monotonic() + _BOUNDED_WAIT_SECONDS
        while not (worktree / "pid").exists():
            assert time.monotonic() < deadline, "the script never started"
            time.sleep(0.01)
        return int((worktree / "pid").read_text(encoding="utf-8"))

    async def scenario() -> int:
        task = asyncio.create_task(run_script(main, _SCRIPT, worktree, os.environ))
        pid = await asyncio.to_thread(wait_for_pid)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        return pid

    with pytest.raises(ProcessLookupError):
        os.kill(asyncio.run(scenario()), 0)

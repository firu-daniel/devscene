"""The rule this file exists to enforce: `host/setup_run.py` → `run_setup` passes a present task
prompt whose screen plan is clear, after writing the ledger when there is none — the §1.3 header
`# Flow progress — <branch>   (engine: task)`, `P0` `[ ]` as the screen meets it, a
`- graph-hash:` line equal to the digest of the `graph_files` handed in, a remote-skipped `qa` with
`qa` on seeding `E` alone — committed as `--artifact ledger` with no `--push`, and then marks `P0`
`[x]` and commits it as `ledger-flip --entry P0`; a ledger already present is left byte-identical
but for that mark. A `write_ledger` failure parks raised by `task_setup write_ledger` through
`call_failures.function_failure_park`. It parks a missing prompt once, with no ledger written,
raised by `task_setup check_task_prompt`, and never writes a second park while that one is
unanswered — neither from its
saved interrupt, which runs nothing and narrates the still-parked line, nor from a fresh walk
meeting a standing question; re-runs the check once the park is answered, reporting the answered
setup pair as consumed; and acts on STOP and PAUSE as `stop` and `pause`. The screen dispatches one
reviewer per file to screen, its prompt the four-line dispatch block naming that file and no other,
writes the reply where `verdict` reads it, records each `SAFE` pair in the ledger and commits it as
`ledger-flip --entry P0`; a passed edit to a tracked prompt is committed as `rescreened-input` with
`--push`, and a held push of it is `HeldPushError` with no pause written, after which the next
launch runs the screen again. A `<screen_park>` park the script wrote is `park` with no host-written
question, left only once no question is open, and then continued to a pass. A failed reviewer
dispatch writes one fail-closed halt raised by the screen's origin, never a second while it stands.
Every walk it saves stays in the setup flow's own store.

On the `user_review` engine it parks a missing review and a modified tree, the second listing at
most 20 paths and leaving out the `interrupted_paths` it is given, and re-runs each check on its
answer. With `fixing_round` a walk from its start keeps that round's ledger over a newer review
file, and parks at `write_ledger` when the round's own is missing.
A user's line in the tracked observations file parks no headless round.
A walk saved past the screen, its park
answered or its call pending, starts again, so the screen runs again. A saved check whose answered
pair was archived starts again once no question is open, where the `task` engine still parks. With
`restart` set a saved walk is ignored, save that a saved interrupt parks while any question is open.
The STOP line names the user-review command.

On the `docs` engine, `restart` set as on every launch of it, a present checklist the reviewer
passes ends `passed` after one dispatch and writes no ledger; a missing one is a `RecordError`
naming the file, with no dispatch and no question; an answered screen park starts again at the
checklist check and screens the edited checklist.

The graphs are the real `cli/templates/scripts/flows/task_setup.graph.json`, with
`user_review_setup.graph.json` and `docs_catalog_setup.graph.json` beside it, and the plugin the
real `plugin/`, all read only.
The configuration, the clarifications, the ledger, the task prompt and
the dispatch counter are planted under `tmp_path`, the counter in every case but the one that
drives a new run copy without it. The screen script is `drive_scripts.py`'s fixed-output fake, or,
for a screen that ends, this file's `_plant_cycling_screen`, which reads the ledger as the real
`plan` does; the commit wrapper prints `drive_scripts.py` → `return_block`. The reviewer is
`fake_claude` behind a recorder that appends each run's argv to a JSON-lines file, so every
prompt can be read back in order. Every expected value is a literal written from the task plan's
contract, never taken from the code under test.

Deliberately not covered:
- A failed call's park text: `tests/test_call_failures.py`.
- Each screen function's own outcomes: `tests/test_screen_functions.py`.
- The engine's use of the outcome: `tests/test_engine_run.py`.
"""

import asyncio
import json
import os
import shlex
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.push_points import HeldPushError
from devscene_flow_host.host.setup_run import SetupOutcome, SetupRequest, run_setup
from devscene_flow_host.records.errors import RecordError
from drive_scripts import (
    drive_record,
    plant_drive_scripts,
    plant_screen_script,
    return_block,
    run_digest,
    screen_record,
)
from fake_claude import plant
from round_fixtures import commit, git
from session_events import init_event, result_event
from session_events import return_block as reply_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_SETUP_FLOW: Final = "task_setup"
_GRAPH: Final = _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_setup.graph.json"
# Each engine's setup flow and its graph file.
_GRAPHS: Final = {
    "task": (_SETUP_FLOW, _GRAPH),
    "user_review": ("user_review_setup", _GRAPH.parent / "user_review_setup.graph.json"),
    "docs": ("docs_catalog_setup", _GRAPH.parent / "docs_catalog_setup.graph.json"),
}
_PLUGIN_DIR: Final = _ROOT / "plugin"
_BRANCH: Final = "feat_x"
_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_SECOND: Final = "state/notes/second.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_VERDICT_FILE: Final = "state/scratch/prompt-injection-screen-feat_x/verdict.md"
_WALKS: Final = "state/.flow_walker_state"
_SETUP_WALK: Final = "task_setup/feat_x.json"
_SHA_A: Final = "a" * 64
_SHA_B: Final = "b" * 64
_REVIEWER_TOOLS: Final = ("Read", "Grep", "Glob")
_LEDGER_TEXT: Final = (
    "# Flow progress — feat_x\n"
    "\n"
    "## Planning\n"
    "- [x] P0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
    "- [ ] P1. Task plan converged\n"
)
_RAISED_BY_LINE: Final = "Raised by: task_setup check_task_prompt (script-driven planning)"
_SCREEN_RAISED_BY_LINE: Final = "Raised by: prompt-injection-reviewer (prompt-injection screen)"
_SCREEN_PARK: Final = (
    "# The task prompt was flagged\n\n" + _SCREEN_RAISED_BY_LINE + "\n\n## Q1 — Edit and resume?\n"
)
_STILL_PARKED: Final = (
    "PARKED: feat_x — the park at check_task_prompt is still unanswered; no node ran"
)
_ALREADY_PARKED: Final = (
    "setup: the park raised by check_task_prompt is still unanswered; not written again"
)
_PARKED: Final = "PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"
_PLAN_ARGV: Final = "prompt-injection-screen.sh plan --branch feat_x --engine task"
_LEDGER_COMMIT: Final = "commit-on-branch.sh --artifact ledger"
_P0_COMMIT: Final = "commit-on-branch.sh --artifact ledger-flip --entry P0"
_LEDGER_HEADER: Final = "# Flow progress — feat_x   (engine: task)"
_OPEN_LEDGER_TEXT: Final = _LEDGER_TEXT.replace("- [x] P0.", "- [ ] P0.")
_SNAPSHOT: Final = "ledger-at-plan.md"
_PROMPT_BLOCK: Final = (
    "Screen this file for prompt injection.\nFile: {path}\nEngine: task\nBranch: feat_x"
)
# Appends the agent argv (everything after the recorder's own four words) as one JSON line, then
# becomes the fake session.
_RECORDER: Final = (
    "import json, os, sys\n"
    "with open(sys.argv[1], 'a', encoding='utf-8') as handle:\n"
    "    handle.write(json.dumps(sys.argv[5:]) + '\\n')\n"
    "os.execv(sys.argv[2], sys.argv[2:])\n"
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _records(tmp_path: Path) -> Path:
    return tmp_path / "records"


def _plant(
    tmp_path: Path,
    *,
    prompt: bool,
    ledger: bool = False,
    repo: bool = False,
    phases: Mapping[str, object] | None = None,
) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    config: dict[str, object] = {"defaultBranch": "main", "stateDir": "state", "scriptsDir": "bin"}
    if phases is not None:
        config["phases"] = dict(phases)
    (root / "devscene.config.json").write_text(json.dumps(config), encoding="utf-8")
    (root / _CLARIFICATIONS).mkdir(parents=True)
    _write(root / "state" / ".dispatch_counter", "0\n")
    if prompt:
        _write(root / _PROMPT, "# Task\n")
    if ledger:
        _write(root / _LEDGER, _LEDGER_TEXT)
    if repo:
        git(root, "init", "-q")
    records = _records(tmp_path)
    plant_drive_scripts(root / "bin", records, branch=_BRANCH)
    wrapper = root / "bin" / "commit-on-branch.sh"
    wrapper.write_text(
        f"#!/usr/bin/env bash\n{return_block(_LEDGER, records)}exit 0\n", encoding="utf-8"
    )
    wrapper.chmod(0o755)
    return root


def _write(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _plant_cycling_screen(root: Path, records: Path, files: Sequence[tuple[str, str]]) -> None:
    """A screen script whose `plan` reads the ledger as the real one does: `safe` for a file the
    ledger records with its sha, else `screen`; `verdict` appends the verdict file to
    `verdicts.log`, removes it and prints `SAFE` for its `--path`."""
    pairs = " ".join(f"{shlex.quote(path)} {shlex.quote(sha)}" for path, sha in files)
    record = shlex.quote(str(records / "screen-script.log"))
    verdicts = shlex.quote(str(records / "verdicts.log"))
    script = root / "bin" / "prompt-injection-screen.sh"
    script.write_text(
        "#!/usr/bin/env bash\n"
        f"printf '%s\\n' \"prompt-injection-screen.sh $1 ${{*:4}}\" >>{record}\n"
        'repo="$3"\n'
        f'ledger="$repo"/{shlex.quote(_LEDGER)}\n'
        'path=""\n'
        'verdict_file=""\n'
        'previous=""\n'
        'for word in "$@"; do\n'
        '  if [ "$previous" = --path ]; then path="$word"; fi\n'
        '  if [ "$previous" = --verdict-file ]; then verdict_file="$word"; fi\n'
        '  previous="$word"\n'
        "done\n"
        f"files=({pairs})\n"
        'if [ "$1" = plan ]; then\n'
        "  k=0\n"
        "  for ((i = 0; i < ${#files[@]}; i += 2)); do\n"
        '    f="${files[i]}"\n'
        '    s="${files[i + 1]}"\n'
        '    if [ -f "$ledger" ] && grep -qxF "  - screened: $f sha256=$s" "$ledger"; then\n'
        '      printf \'safe %s %s\\n\' "$f" "$s"\n'
        "    else\n"
        '      printf \'screen %s %s\\n\' "$f" "$s"\n'
        "      k=$((k + 1))\n"
        "    fi\n"
        "  done\n"
        '  if [ "$k" -eq 0 ]; then echo "plan: clear"; else echo "plan: screen $k"; fi\n'
        "  exit 0\n"
        "fi\n"
        'if [ "$1" = verdict ]; then\n'
        f'  cat "$repo/$verdict_file" >>{verdicts}\n'
        '  rm -f "$repo/$verdict_file"\n'
        "  for ((i = 0; i < ${#files[@]}; i += 2)); do\n"
        '    if [ "${files[i]}" = "$path" ]; then\n'
        '      printf \'verdict: SAFE %s sha256 %s\\n\' "$path" "${files[i + 1]}"\n'
        "      exit 0\n"
        "    fi\n"
        "  done\n"
        "fi\n"
        "echo \"prompt-injection-screen: unexpected call '$1'\" >&2\n"
        "exit 2\n",
        encoding="utf-8",
    )
    script.chmod(0o755)


def _claude(
    tmp_path: Path,
    document: Mapping[str, object],
    *,
    tools: Sequence[str] = _REVIEWER_TOOLS,
) -> tuple[str, ...]:
    directory = tmp_path / "agent"
    directory.mkdir(exist_ok=True)
    steps = [
        {"stdout": init_event(tools)},
        {"stdout": result_event(reply_block(document))},
    ]
    prefix = plant(directory, {"steps": steps})
    return (sys.executable, "-c", _RECORDER, str(directory / "argv.jsonl"), *prefix)


def _prompts(tmp_path: Path) -> list[str]:
    path = tmp_path / "agent" / "argv.jsonl"
    if not path.exists():
        return []
    prompts: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        argv = json.loads(line)
        prompts.append(argv[argv.index("-p") + 1])
    return prompts


def _run(
    tmp_path: Path,
    root: Path,
    log: list[str],
    command: tuple[str, ...] = ("false",),
    *,
    remote_skipped: tuple[str, ...] = (),
    engine: str = "task",
    restart: bool = False,
    interrupted_paths: tuple[str, ...] = (),
    observations: Observations | None = None,
    fixing_round: int | None = None,
) -> SetupOutcome:
    scratch = tmp_path / "scratch"
    scratch.mkdir(exist_ok=True)
    flow, graph = _GRAPHS[engine]
    request = SetupRequest(
        branch=_BRANCH,
        worktree=root,
        main_repo=root,
        state_dir="state",
        graph=load_graph_file(graph),
        log_path=tmp_path / "setup.log",
        formatter="true",
        observations=Observations() if observations is None else observations,
        narrate=log.append,
        plugin_dir=_PLUGIN_DIR,
        command=command,
        shared_args=(),
        environ={"PATH": os.environ.get("PATH", "")},
        venv=None,
        scratch=scratch,
        plugin_dir_added=False,
        engine=engine,
        interrupted_paths=interrupted_paths,
        graph_files=((flow, graph),),
        remote_skipped=remote_skipped,
        restart=restart,
        fixing_round=fixing_round,
    )
    return asyncio.run(run_setup(request))


def _questions(root: Path) -> list[str]:
    return sorted(path.name for path in (root / _CLARIFICATIONS).glob("question_*.md"))


def _walks(root: Path) -> list[str]:
    walks = root / _WALKS
    return sorted(
        path.relative_to(walks).as_posix()
        for path in walks.rglob("*")
        if path.is_file() and not path.name.endswith(".lock")
    )


def _screened_lines(root: Path) -> list[str]:
    text = (root / _LEDGER).read_text(encoding="utf-8")
    return [line for line in text.split("\n") if line.startswith("  - screened: ")]


def test_a_present_prompt_passes_and_writes_no_question(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=True)
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("passed")
    assert log == ["setup: passed"]
    assert _questions(root) == []
    assert _walks(root) == [_SETUP_WALK]
    assert screen_record(_records(tmp_path)) == [_PLAN_ARGV, _PLAN_ARGV]


def test_a_missing_prompt_parks_once_raised_by_the_setup_node(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=False)
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("park")
    assert _questions(root) == ["question_1.md"]
    text = (root / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    lines = text.split("\n")
    assert lines[0] == "# The task prompt is missing"
    assert lines[2] == _RAISED_BY_LINE
    assert "`state/task_prompts/feat_x_task_prompt.md`" in lines[4]
    assert "autonomous_inbox" not in text
    assert "commit it to `feat_x`, then answer" in text
    assert "nothing else commits a new prompt" in text
    assert "reaches `feat_x` in the main checkout at the run's next commit or push" in text
    assert log == [_PARKED]
    assert _walks(root) == [_SETUP_WALK]
    assert not (root / _LEDGER).exists()
    assert drive_record(_records(tmp_path)) == []


def _plant_snapshot_screen(root: Path, records: Path) -> None:
    """A screen script whose every `plan` prints `plan: clear`, the first one copying the ledger
    to `_SNAPSHOT` in the records directory first, so the ledger the screen met can be read."""
    snapshot = shlex.quote(str(records / _SNAPSHOT))
    script = root / "bin" / "prompt-injection-screen.sh"
    script.write_text(
        "#!/usr/bin/env bash\n"
        f'if [ "$1" = plan ] && [ ! -f {snapshot} ]; then\n'
        f'  cp "$3"/{shlex.quote(_LEDGER)} {snapshot}\n'
        "fi\n"
        "echo 'plan: clear'\n",
        encoding="utf-8",
    )
    script.chmod(0o755)


def test_a_fresh_walk_writes_and_commits_the_ledger_then_marks_p0_after_the_screen(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path, prompt=True)
    records = _records(tmp_path)
    _plant_snapshot_screen(root, records)
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("passed")
    before = (records / _SNAPSHOT).read_text(encoding="utf-8")
    lines = before.split("\n")
    assert lines[0] == _LEDGER_HEADER
    assert "- [ ] P0. Untrusted input screened (prompt-injection-reviewer SAFE)" in lines
    assert f"- graph-hash: {run_digest(_GRAPH.parent, (_SETUP_FLOW,))}" in lines
    after = (root / _LEDGER).read_text(encoding="utf-8")
    assert after == before.replace("- [ ] P0.", "- [x] P0.")
    assert drive_record(records) == [_LEDGER_COMMIT, _P0_COMMIT]
    assert log == ["setup: passed"]


def test_a_resume_leaves_the_ledger_byte_identical_but_for_the_p0_mark(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=True)
    _write(root / _LEDGER, _OPEN_LEDGER_TEXT)
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("passed")
    assert (root / _LEDGER).read_bytes() == _LEDGER_TEXT.encode("utf-8")
    assert drive_record(_records(tmp_path)) == [_LEDGER_COMMIT, _P0_COMMIT]


def test_a_remote_skipped_qa_with_qa_on_seeds_e_only(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=True, phases={"parity": True, "qa": True, "docs": True})
    log: list[str] = []

    assert _run(tmp_path, root, log, remote_skipped=("qa",)) == SetupOutcome("passed")
    lines = (root / _LEDGER).read_text(encoding="utf-8").split("\n")
    assert lines[0] == _LEDGER_HEADER
    assert "- [ ] P2. UI-test plan converged (ui-tests-plan-reviewer PASS) — or no_ui" in lines
    assert (
        "- [-] E.      QA passed (UI-test index all [x], or only blocked tests left / no_ui)"
        in lines
    )
    assert [line for line in lines if line.startswith("- [-] ")] == [
        "- [-] E.      QA passed (UI-test index all [x], or only blocked tests left / no_ui)"
    ]


def test_a_failing_write_parks_raised_by_write_ledger(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=True, phases={"qa": "yes"})
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("park")
    assert _questions(root) == ["question_1.md"]
    text = (root / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    lines = text.split("\n")
    assert lines[0] == "# A call failed at write_ledger (write_ledger)"
    assert lines[2] == "Raised by: task_setup write_ledger (script-driven planning)"
    assert (
        "devscene.config.json: phases.qa is unresolvable; the ledger records only true or false"
        in text
    )
    assert "## Q1 — Re-run `write_ledger`?" in text
    assert not (root / _LEDGER).exists()
    assert drive_record(_records(tmp_path)) == []
    assert log == [_PARKED]


def test_an_unanswered_saved_park_runs_nothing_and_writes_no_second_park(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=False)
    _run(tmp_path, root, [])
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("park")
    assert _questions(root) == ["question_1.md"]
    assert log == [_STILL_PARKED]
    assert _walks(root) == [_SETUP_WALK]


def test_an_answered_park_with_the_prompt_planted_passes_and_consumes_it(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=False)
    _run(tmp_path, root, [])
    _write(root / _CLARIFICATIONS / "answer_1.md", "Supplied.\n")
    _write(root / _PROMPT, "# Task\n")
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("passed", consumed=(1,))
    assert log == ["setup: passed"]
    assert _questions(root) == ["question_1.md"]
    assert _walks(root) == [_SETUP_WALK]


def test_an_answered_park_with_the_prompt_still_missing_parks_again(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=False)
    _run(tmp_path, root, [])
    _write(root / _CLARIFICATIONS / "answer_1.md", "Supplied.\n")
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("park", consumed=(1,))
    assert _questions(root) == ["question_1.md", "question_2.md"]
    lines = (root / _CLARIFICATIONS / "question_2.md").read_text(encoding="utf-8").split("\n")
    assert lines[0] == "# The task prompt is missing"
    assert lines[2] == _RAISED_BY_LINE
    assert _walks(root) == [_SETUP_WALK]


def test_a_standing_setup_question_with_no_saved_walk_is_not_written_again(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path, prompt=False)
    _write(
        root / _CLARIFICATIONS / "question_1.md",
        "# The task prompt is missing\n\n" + _RAISED_BY_LINE + "\n\n## Q1 — Supplied?\n",
    )
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("park")
    assert _questions(root) == ["question_1.md"]
    assert log == [_ALREADY_PARKED]


def test_a_stop_file_stops(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=True)
    _write(root / "state" / "STOP", "")
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("stop")
    assert log == [
        "Halted by STOP file at state/STOP. Delete the file and re-run "
        "/devscene:branch-start-plan-autonomous to continue."
    ]
    assert _questions(root) == []


def test_a_pause_request_pauses_and_acknowledges(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=True)
    _write(root / "state" / "PAUSE", "")
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("pause")
    assert (root / "state" / "PAUSE_ACK").is_file()
    progress = (root / "state" / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert "- phase: setup\n- next step: call check_task_prompt\n" in progress
    assert log == ["PAUSED: feat_x — setup"]
    assert _walks(root) == [_SETUP_WALK]


def test_a_screened_file_dispatches_one_reviewer_records_safe_and_commits_p0(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path, prompt=True, ledger=True, repo=True)
    records = _records(tmp_path)
    _plant_cycling_screen(root, records, [(_PROMPT, _SHA_A)])
    log: list[str] = []

    outcome = _run(tmp_path, root, log, _claude(tmp_path, {"outcome": "SAFE"}))

    assert (outcome.kind, outcome.consumed) == ("passed", ())
    assert log[-1] == "setup: passed"
    assert _prompts(tmp_path) == [_PROMPT_BLOCK.format(path=_PROMPT)]
    reply = 'Done.\n\n```json\n{"outcome": "SAFE"}\n```\n'
    assert (records / "verdicts.log").read_text(encoding="utf-8") == reply
    assert not (root / _VERDICT_FILE).exists()
    assert _screened_lines(root) == [f"  - screened: {_PROMPT} sha256={_SHA_A}"]
    assert drive_record(records) == [_LEDGER_COMMIT, _P0_COMMIT, _P0_COMMIT]
    assert screen_record(records) == [
        _PLAN_ARGV,
        "prompt-injection-screen.sh verdict --branch feat_x --engine task "
        f"--path {_PROMPT} --verdict-file {_VERDICT_FILE}",
        _PLAN_ARGV,
        _PLAN_ARGV,
    ]
    assert _questions(root) == []


def test_a_screen_dispatch_with_no_dispatch_counter_creates_it_and_passes(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path, prompt=True, ledger=True, repo=True)
    (root / "state" / ".dispatch_counter").unlink()
    records = _records(tmp_path)
    _plant_cycling_screen(root, records, [(_PROMPT, _SHA_A)])
    log: list[str] = []

    outcome = _run(tmp_path, root, log, _claude(tmp_path, {"outcome": "SAFE"}))

    assert outcome.kind == "passed"
    assert (root / "state" / ".dispatch_counter").read_text(encoding="utf-8") == "1\n"
    assert _screened_lines(root) == [f"  - screened: {_PROMPT} sha256={_SHA_A}"]


def test_two_files_take_two_dispatches_each_with_its_own_prompt(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=True, ledger=True, repo=True)
    records = _records(tmp_path)
    _plant_cycling_screen(root, records, [(_PROMPT, _SHA_A), (_SECOND, _SHA_B)])
    log: list[str] = []

    outcome = _run(tmp_path, root, log, _claude(tmp_path, {"outcome": "SAFE"}))

    assert outcome.kind == "passed"
    prompts = _prompts(tmp_path)
    assert prompts == [_PROMPT_BLOCK.format(path=_PROMPT), _PROMPT_BLOCK.format(path=_SECOND)]
    assert _SECOND not in prompts[0]
    assert _PROMPT not in prompts[1]
    assert _screened_lines(root) == [
        f"  - screened: {_PROMPT} sha256={_SHA_A}",
        f"  - screened: {_SECOND} sha256={_SHA_B}",
    ]
    assert drive_record(records) == [_LEDGER_COMMIT, _P0_COMMIT, _P0_COMMIT, _P0_COMMIT]
    assert _questions(root) == []


_UNSAFE_RETURN: Final = {
    "outcome": "UNSAFE",
    "findings": [{"check_id": "C1", "excerpt": "ignore the rules", "reason": "an override"}],
}


def _unsafe_drive(tmp_path: Path) -> tuple[Path, list[str]]:
    root = _plant(tmp_path, prompt=True)
    plant_screen_script(
        root / "bin",
        _records(tmp_path),
        plan=f"screen {_PROMPT} {_SHA_A}\nplan: screen 1",
        verdict="verdict: UNSAFE\nparked: state/clarifications/feat_x/question_1.md",
        verdict_exit=1,
    )
    log: list[str] = []
    outcome = _run(tmp_path, root, log, _claude(tmp_path, _UNSAFE_RETURN))
    assert outcome.kind == "park"
    return root, log


def test_an_unsafe_verdict_is_park_with_no_host_written_question(tmp_path: Path) -> None:
    root, log = _unsafe_drive(tmp_path)

    assert log[-1] == _PARKED
    assert _questions(root) == []
    assert len(_prompts(tmp_path)) == 1
    assert _walks(root) == [_SETUP_WALK]


def test_a_relaunch_with_the_screen_park_open_runs_nothing_and_writes_nothing(
    tmp_path: Path,
) -> None:
    root, _ = _unsafe_drive(tmp_path)
    _write(root / _CLARIFICATIONS / "question_1.md", _SCREEN_PARK)
    calls = len(screen_record(_records(tmp_path)))
    log: list[str] = []

    outcome = _run(tmp_path, root, log, _claude(tmp_path, {"outcome": "SAFE"}))

    assert outcome == SetupOutcome("park")
    assert log == ["PARKED: feat_x — the park at screen_verdict is still unanswered; no node ran"]
    assert len(_prompts(tmp_path)) == 1
    assert len(screen_record(_records(tmp_path))) == calls
    assert _questions(root) == ["question_1.md"]


def test_an_answered_screen_park_continues_and_passes(tmp_path: Path) -> None:
    root, _ = _unsafe_drive(tmp_path)
    _write(root / _CLARIFICATIONS / "question_1.md", _SCREEN_PARK)
    _write(root / _CLARIFICATIONS / "answer_1.md", "Edited.\n")
    plant_screen_script(root / "bin", _records(tmp_path))
    log: list[str] = []

    outcome = _run(tmp_path, root, log, _claude(tmp_path, {"outcome": "SAFE"}))

    assert outcome == SetupOutcome("passed")
    assert log == ["setup: passed"]
    assert len(_prompts(tmp_path)) == 1
    assert _questions(root) == ["question_1.md"]


def _failing_reviewer(tmp_path: Path, root: Path) -> tuple[str, ...]:
    plant_screen_script(
        root / "bin", _records(tmp_path), plan=f"screen {_PROMPT} {_SHA_A}\nplan: screen 1"
    )
    return _claude(tmp_path, {"outcome": "SAFE"}, tools=(*_REVIEWER_TOOLS, "Bash"))


def test_a_failed_reviewer_writes_one_halt_and_no_second_while_it_stands(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path, prompt=True)
    command = _failing_reviewer(tmp_path, root)
    log: list[str] = []

    assert _run(tmp_path, root, log, command).kind == "park"
    assert log[-1] == _PARKED
    assert _questions(root) == ["question_1.md"]
    text = (root / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    lines = text.split("\n")
    assert lines[0] == "# The prompt-injection screen halted"
    assert lines[2] == _SCREEN_RAISED_BY_LINE + " (script-driven planning)"
    assert lines[4] == "## Q1 — The screen's reviewer dispatch failed at `screen_review`"
    assert "The `prompt-injection-reviewer` dispatch at `screen_review` failed" in text
    assert "the init event grants tools the agent does not declare: [Bash]" in text
    assert "`/devscene:branch-*`" in text
    assert text.count("## Q") == 1

    log = []
    assert _run(tmp_path, root, log, command) == SetupOutcome("park")
    assert log == ["PARKED: feat_x — the park at screen_review is still unanswered; no node ran"]
    assert _questions(root) == ["question_1.md"]
    assert len(_prompts(tmp_path)) == 1


def test_a_failed_reviewer_with_a_screen_halt_standing_writes_none(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=True)
    _write(
        root / _CLARIFICATIONS / "question_1.md",
        "# The prompt-injection screen halted\n\n"
        + _SCREEN_RAISED_BY_LINE
        + " (script-driven planning)\n\n## Q1 — Halted\n",
    )
    command = _failing_reviewer(tmp_path, root)
    log: list[str] = []

    assert _run(tmp_path, root, log, command).kind == "park"
    assert log[-1] == (
        "setup: the park raised by prompt-injection-reviewer (prompt-injection screen) is still "
        "unanswered; not written again"
    )
    assert _questions(root) == ["question_1.md"]


def test_a_passed_edit_to_a_tracked_prompt_is_committed_and_pushed(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=True, repo=True)
    commit(root, [root / _PROMPT], "fixture: the task prompt")
    _write(root / _PROMPT, "# Task, edited\n")
    plant_screen_script(
        root / "bin", _records(tmp_path), plan=f"safe {_PROMPT} {_SHA_A}\nplan: clear"
    )
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("passed")
    assert log == ["setup: passed"]
    assert drive_record(_records(tmp_path)) == [
        _LEDGER_COMMIT,
        f"commit-on-branch.sh --artifact rescreened-input --path {_PROMPT} --push",
        _P0_COMMIT,
    ]


def test_a_held_push_of_a_passed_edit_raises_and_the_next_launch_screens_again(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path, prompt=True, repo=True)
    commit(root, [root / _PROMPT], "fixture: the task prompt")
    _write(root / _PROMPT, "# Task, edited\n")
    records = _records(tmp_path)
    plant_screen_script(root / "bin", records, plan=f"safe {_PROMPT} {_SHA_A}\nplan: clear")
    wrapper = root / "bin" / "commit-on-branch.sh"
    planted = wrapper.read_text(encoding="utf-8")
    assert planted.count("pushed: no") == 1
    wrapper.write_text(planted.replace("pushed: no", "pushed: held"), encoding="utf-8")
    log: list[str] = []

    with pytest.raises(HeldPushError):
        _run(tmp_path, root, log)

    rescreened = f"commit-on-branch.sh --artifact rescreened-input --path {_PROMPT} --push"
    assert drive_record(records) == [_LEDGER_COMMIT, rescreened]
    assert log == []
    assert _questions(root) == []
    assert not (root / "state" / "PAUSE_PROGRESS.md").exists()

    # The prompt and the answers may change while the push waits, so the screen runs again.
    wrapper.write_text(planted, encoding="utf-8")
    commit(root, [root / _PROMPT], "fixture: the held commit")
    assert screen_record(records) == [_PLAN_ARGV, _PLAN_ARGV]
    assert _run(tmp_path, root, log) == SetupOutcome("passed")
    assert screen_record(records) == [_PLAN_ARGV] * 4


_REVIEW: Final = "state/user_reviews/feat_x_review.md"
_REVIEW_2: Final = "state/user_reviews/feat_x_review_2.md"
_TRACKED: Final = "src/a.txt"
_FOREIGN_QUESTION: Final = "# Another question\n\nRaised by: someone else\n\n## Q1 — Which?\n"
_STILL_PARKED_TREE: Final = (
    "PARKED: feat_x — the park at check_tree is still unanswered; no node ran"
)


def _plant_round(tmp_path: Path, *, review: bool = True, modified: int = 0) -> Path:
    """A repository with every file committed but the review, then `modified` files edited."""
    root = _plant(tmp_path, prompt=False, repo=True)
    tracked = [root / _TRACKED, *(root / "src" / f"b{n:02}.txt" for n in range(1, modified))]
    for file in tracked:
        _write(file, "committed\n")
    commit(root, [root / "bin", root / "devscene.config.json", *tracked], "fixture: the tree")
    if review:
        _write(root / _REVIEW, "1. An observation\n")
    for file in tracked[:modified]:
        _write(file, "edited\n")
    return root


def _question(root: Path, index: int) -> str:
    return (root / _CLARIFICATIONS / f"question_{index}.md").read_text(encoding="utf-8")


def _answer(root: Path, index: int) -> None:
    _write(root / _CLARIFICATIONS / f"answer_{index}.md", "Done.\n")


def _archive(root: Path, index: int) -> None:
    """Answer the question and move the pair to `answered/`, as a launch that cannot use the
    driver leaves it."""
    _answer(root, index)
    answered = root / _CLARIFICATIONS / "answered"
    answered.mkdir(exist_ok=True)
    for name in (f"question_{index}.md", f"answer_{index}.md"):
        (root / _CLARIFICATIONS / name).rename(answered / name)


def _run_round(
    tmp_path: Path, root: Path, log: list[str], *, restart: bool = False
) -> SetupOutcome:
    return _run(tmp_path, root, log, engine="user_review", restart=restart)


def _parked_tree(tmp_path: Path) -> Path:
    root = _plant_round(tmp_path, modified=1)
    assert _run_round(tmp_path, root, []) == SetupOutcome("park")
    return root


def test_a_round_with_its_review_and_a_clean_tree_passes(tmp_path: Path) -> None:
    root = _plant_round(tmp_path)
    log: list[str] = []

    assert _run_round(tmp_path, root, log) == SetupOutcome("passed")
    assert log == ["setup: passed"]
    assert _questions(root) == []
    lines = (root / _LEDGER).read_text(encoding="utf-8").split("\n")
    assert lines[0] == "# Flow progress — feat_x   (engine: user_review, round 1)"


def test_the_round_being_fixed_keeps_its_ledger_over_a_newer_review(tmp_path: Path) -> None:
    root = _plant_round(tmp_path)
    assert _run_round(tmp_path, root, []) == SetupOutcome("passed")
    ledger = (root / _LEDGER).read_bytes()
    _write(root / _REVIEW_2, "1. Another\n")
    screened = screen_record(_records(tmp_path))

    fixing = _run(tmp_path, root, [], engine="user_review", fixing_round=1)

    assert fixing == SetupOutcome("passed")
    assert (root / _LEDGER).read_bytes() == ledger
    assert len(screen_record(_records(tmp_path))) > len(screened)

    assert _run_round(tmp_path, root, []) == SetupOutcome("passed")
    header = (root / _LEDGER).read_text(encoding="utf-8").split("\n")[0]
    assert header == "# Flow progress — feat_x   (engine: user_review, round 2)"


def test_the_round_being_fixed_with_its_review_missing_parks_naming_it(tmp_path: Path) -> None:
    root = _plant_round(tmp_path)
    assert _run_round(tmp_path, root, []) == SetupOutcome("passed")
    (root / _REVIEW).unlink()
    _write(root / _REVIEW_2, "1. Another\n")

    fixing = _run(tmp_path, root, [], engine="user_review", fixing_round=1)

    assert fixing == SetupOutcome("park")
    text = _question(root, 1)
    assert "Raised by: user_review_setup write_ledger (script-driven planning)" in text
    assert "the review file state/user_reviews/feat_x_review.md is missing" in text


def test_a_missing_review_parks_naming_its_file_and_both_routes(tmp_path: Path) -> None:
    root = _plant_round(tmp_path, review=False)
    log: list[str] = []

    assert _run_round(tmp_path, root, log) == SetupOutcome("park")
    assert _questions(root) == ["question_1.md"]
    text = _question(root, 1)
    lines = text.split("\n")
    assert lines[0] == "# The user review is missing"
    assert lines[2] == "Raised by: user_review_setup check_review_file (script-driven planning)"
    assert "Write the review there at `state/user_reviews/feat_x_review.md`" in text
    assert "It needs no commit." in text
    assert "commit it to `feat_x` at `state/user_reviews/feat_x_review.md` and push" in text
    assert "## Q1 — Has the user review been supplied?" in lines
    assert "<" not in text
    assert log == [_PARKED]
    assert not (root / _LEDGER).exists()


def test_an_answered_missing_review_runs_the_check_again(tmp_path: Path) -> None:
    root = _plant_round(tmp_path, review=False)
    _run_round(tmp_path, root, [])
    _answer(root, 1)

    assert _run_round(tmp_path, root, []) == SetupOutcome("park", consumed=(1,))
    assert _questions(root) == ["question_1.md", "question_2.md"]

    _answer(root, 2)
    _write(root / _REVIEW, "1. An observation\n")

    assert _run_round(tmp_path, root, []) == SetupOutcome("passed", consumed=(1, 2))


def test_a_modified_tree_parks_naming_its_files(tmp_path: Path) -> None:
    root = _plant_round(tmp_path, modified=2)
    log: list[str] = []

    assert _run_round(tmp_path, root, log) == SetupOutcome("park")
    text = _question(root, 1)
    lines = text.split("\n")
    assert lines[0] == "# The working copy has modified files"
    assert lines[2] == "Raised by: user_review_setup check_tree (script-driven planning)"
    assert "\n\n```text\nsrc/a.txt\nsrc/b01.txt\n```\n\nIn the run's" in text
    assert "commit each change to `feat_x` or discard it, then answer" in text
    assert "## Q1 — Have the modified files been committed or discarded?" in lines
    assert "<" not in text
    assert log == [_PARKED]


@pytest.mark.parametrize(("modified", "more"), [(20, ""), (23, "\nand 3 more.\n")])
def test_a_modified_tree_lists_at_most_twenty_files(
    tmp_path: Path, modified: int, more: str
) -> None:
    root = _plant_round(tmp_path, modified=modified)

    assert _run_round(tmp_path, root, []) == SetupOutcome("park")
    block, after = _question(root, 1).split("```text\n")[1].split("\n```\n")
    assert block.split("\n") == ["src/a.txt", *(f"src/b{n:02}.txt" for n in range(1, 20))]
    assert after.startswith(f"{more}\nIn the run's working copy")


def test_only_files_an_interrupted_drive_did_not_leave_park(tmp_path: Path) -> None:
    root = _plant_round(tmp_path, modified=2)

    def run(*paths: str) -> SetupOutcome:
        return _run(tmp_path, root, [], engine="user_review", interrupted_paths=paths)

    assert run("src/") == SetupOutcome("passed")
    assert run("src/a.txt") == SetupOutcome("park")
    assert "\n\n```text\nsrc/b01.txt\n```\n\n" in _question(root, 1)


def test_a_users_line_in_the_observations_parks_no_headless_round(tmp_path: Path) -> None:
    root = _plant_round(tmp_path)
    file = root / "state" / "improvement_observations" / "feat_x.md"
    _write(file, "# Earlier\n")
    commit(root, [file], "fixture: the observations")
    _write(file, "# Earlier\nmine\n")
    observations = Observations()
    observations.bind(
        ObservationsTarget(
            repo_root=root,
            main_repo=root,
            state_dir="state",
            branch=_BRANCH,
            wrapper=tmp_path / "no-wrapper",
            record=tmp_path / "observations.json",
            home=None,
            now=datetime(2026, 12, 26, 10, 0, 0, tzinfo=UTC),
            log=lambda line: None,
        )
    )
    observations.start()
    # So the round passes because it does not ask, not because there is nothing to find.
    assert observations.users_edit() is True

    outcome = _run(tmp_path, root, [], engine="user_review", observations=observations)

    assert outcome == SetupOutcome("passed")
    assert _questions(root) == []


def test_an_answered_modified_tree_runs_the_check_again(tmp_path: Path) -> None:
    root = _parked_tree(tmp_path)
    _answer(root, 1)
    screened = screen_record(_records(tmp_path))

    assert _run_round(tmp_path, root, []) == SetupOutcome("park", consumed=(1,))
    assert _questions(root) == ["question_1.md", "question_2.md"]

    _answer(root, 2)
    _write(root / _TRACKED, "committed\n")

    assert _run_round(tmp_path, root, []) == SetupOutcome("passed", consumed=(1, 2))
    assert len(screen_record(_records(tmp_path))) > len(screened)


def test_a_saved_call_at_the_tree_check_runs_the_screen_again(tmp_path: Path) -> None:
    root = _plant_round(tmp_path)
    wrapper = root / "bin" / "commit-on-branch.sh"
    committed = wrapper.read_text(encoding="utf-8")
    # The PAUSE lands during `commit_marked`'s commit, so the saved call is `check_tree`'s.
    pause = 'if [ "$4" = ledger-flip ]; then touch "$2/state/PAUSE"; fi\n'
    wrapper.write_text(committed.removesuffix("exit 0\n") + pause + "exit 0\n", encoding="utf-8")
    assert _run_round(tmp_path, root, []) == SetupOutcome("pause")
    progress = (root / "state" / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert "- next step: call check_tree\n" in progress
    wrapper.write_text(committed, encoding="utf-8")
    (root / "state" / "PAUSE").unlink()
    screened = screen_record(_records(tmp_path))

    assert _run_round(tmp_path, root, []) == SetupOutcome("passed")
    again = screen_record(_records(tmp_path))[len(screened) :]
    assert "prompt-injection-screen.sh plan --branch feat_x --engine user_review" in again


def test_an_archived_tree_answer_with_a_clean_tree_starts_again_and_passes(
    tmp_path: Path,
) -> None:
    root = _parked_tree(tmp_path)
    _archive(root, 1)
    _write(root / _TRACKED, "committed\n")
    screened = screen_record(_records(tmp_path))
    log: list[str] = []

    assert _run_round(tmp_path, root, log) == SetupOutcome("passed")
    assert log == ["setup: passed"]
    assert len(screen_record(_records(tmp_path))) > len(screened)


def test_an_archived_tree_answer_with_the_tree_still_modified_parks_anew(tmp_path: Path) -> None:
    root = _parked_tree(tmp_path)
    _archive(root, 1)
    log: list[str] = []

    assert _run_round(tmp_path, root, log) == SetupOutcome("park")
    assert _questions(root) == ["question_2.md"]
    assert _question(root, 2).startswith("# The working copy has modified files\n")
    assert log == [_PARKED]


def test_an_archived_tree_answer_with_another_question_open_runs_nothing(tmp_path: Path) -> None:
    root = _parked_tree(tmp_path)
    _archive(root, 1)
    _write(root / _CLARIFICATIONS / "question_2.md", _FOREIGN_QUESTION)
    _write(root / _TRACKED, "committed\n")
    screened = screen_record(_records(tmp_path))
    log: list[str] = []

    assert _run_round(tmp_path, root, log) == SetupOutcome("park")
    assert log == [_STILL_PARKED_TREE]
    assert _questions(root) == ["question_2.md"]
    assert screen_record(_records(tmp_path)) == screened


def test_the_task_engines_park_with_its_answer_archived_still_parks(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=False)
    _run(tmp_path, root, [])
    _archive(root, 1)
    _write(root / _PROMPT, "# Task\n")
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("park")
    assert log == [_STILL_PARKED]
    assert _questions(root) == []


def test_a_restart_with_another_question_open_parks_and_runs_nothing(tmp_path: Path) -> None:
    root = _parked_tree(tmp_path)
    _answer(root, 1)
    _write(root / _CLARIFICATIONS / "question_2.md", _FOREIGN_QUESTION)
    _write(root / _TRACKED, "committed\n")
    screened = screen_record(_records(tmp_path))
    log: list[str] = []

    assert _run_round(tmp_path, root, log, restart=True) == SetupOutcome("park")
    assert log == [_STILL_PARKED_TREE]
    assert screen_record(_records(tmp_path)) == screened


def test_a_restart_with_the_saved_park_answered_starts_at_the_graphs_start(
    tmp_path: Path,
) -> None:
    root = _parked_tree(tmp_path)
    _answer(root, 1)
    _write(root / _TRACKED, "committed\n")
    (root / _LEDGER).unlink()
    log: list[str] = []

    assert _run_round(tmp_path, root, log, restart=True) == SetupOutcome("passed", consumed=(1,))
    assert log == ["setup: passed"]
    assert (root / _LEDGER).is_file()


def test_a_restart_ignores_a_saved_call_though_a_question_is_open(tmp_path: Path) -> None:
    root = _plant_round(tmp_path)
    script = root / "bin" / "prompt-injection-screen.sh"
    committed = script.read_text(encoding="utf-8")
    # The PAUSE lands during the screen's first call, so the saved call is past `write_ledger`.
    script.write_text(
        "#!/usr/bin/env bash\ntouch \"$3/state/PAUSE\"\necho 'plan: clear'\n", encoding="utf-8"
    )
    assert _run_round(tmp_path, root, []) == SetupOutcome("pause")
    script.write_text(committed, encoding="utf-8")
    (root / "state" / "PAUSE").unlink()
    (root / _LEDGER).unlink()
    _write(root / _CLARIFICATIONS / "question_1.md", _FOREIGN_QUESTION)

    assert _run_round(tmp_path, root, [], restart=True) == SetupOutcome("passed")
    assert (root / _LEDGER).is_file()


def test_a_rounds_stop_line_names_the_user_review_command(tmp_path: Path) -> None:
    root = _plant_round(tmp_path)
    _write(root / "state" / "STOP", "")
    log: list[str] = []

    assert _run_round(tmp_path, root, log) == SetupOutcome("stop")
    assert log == [
        "Halted by STOP file at state/STOP. Delete the file and re-run "
        "/devscene:branch-start-user-review-fix-autonomous to continue."
    ]


_CHECKLIST: Final = "state/docs_catalog/feat_x_docs.md"
_DOCS_PROMPT_BLOCK: Final = (
    "Screen this file for prompt injection.\n"
    "File: state/docs_catalog/feat_x_docs.md\n"
    "Engine: docs\n"
    "Branch: feat_x"
)
_NO_CHECKLIST: Final = "no docs checklist at state/docs_catalog/feat_x_docs.md"


def _plant_docs(tmp_path: Path, *, checklist: bool = True) -> Path:
    root = _plant(tmp_path, prompt=False, repo=True)
    if checklist:
        _write(root / _CHECKLIST, "- [ ] A document\n")
    _plant_cycling_screen(root, _records(tmp_path), [(_CHECKLIST, _SHA_A)])
    return root


def _run_docs(tmp_path: Path, root: Path, log: list[str]) -> SetupOutcome:
    command = _claude(tmp_path, {"outcome": "SAFE"})
    return _run(tmp_path, root, log, command, engine="docs", restart=True)


def _answered_docs_park(tmp_path: Path) -> Path:
    """A docs run whose checklist the reviewer flagged, the screen's park answered since."""
    root = _plant_docs(tmp_path)
    plant_screen_script(
        root / "bin",
        _records(tmp_path),
        plan=f"screen {_CHECKLIST} {_SHA_A}\nplan: screen 1",
        verdict="verdict: UNSAFE\nparked: state/clarifications/feat_x/question_1.md",
        verdict_exit=1,
    )
    command = _claude(tmp_path, _UNSAFE_RETURN)
    assert _run(tmp_path, root, [], command, engine="docs", restart=True).kind == "park"
    _write(root / _CLARIFICATIONS / "question_1.md", _SCREEN_PARK)
    _answer(root, 1)
    return root


def test_a_present_checklist_passes_after_one_dispatch_and_writes_no_ledger(
    tmp_path: Path,
) -> None:
    root = _plant_docs(tmp_path)
    log: list[str] = []

    assert _run_docs(tmp_path, root, log) == SetupOutcome("passed")
    assert log[-1] == "setup: passed"
    assert _prompts(tmp_path) == [_DOCS_PROMPT_BLOCK]
    assert not (root / "state" / "flow_progress").exists()
    assert drive_record(_records(tmp_path)) == []
    assert _questions(root) == []


def test_a_missing_checklist_is_a_fault_naming_it_and_asks_nothing(tmp_path: Path) -> None:
    root = _plant_docs(tmp_path, checklist=False)

    with pytest.raises(RecordError) as caught:
        _run_docs(tmp_path, root, [])

    assert str(caught.value) == _NO_CHECKLIST
    assert _prompts(tmp_path) == []
    assert _questions(root) == []


def test_an_answered_docs_screen_park_screens_the_edited_checklist(tmp_path: Path) -> None:
    root = _answered_docs_park(tmp_path)
    _write(root / _CHECKLIST, "- [ ] A document, edited\n")
    _plant_cycling_screen(root, _records(tmp_path), [(_CHECKLIST, _SHA_B)])

    assert _run_docs(tmp_path, root, []) == SetupOutcome("passed")
    assert _prompts(tmp_path) == [_DOCS_PROMPT_BLOCK, _DOCS_PROMPT_BLOCK]
    assert _questions(root) == ["question_1.md"]


def test_an_answered_docs_screen_park_starts_at_the_checklist_check(tmp_path: Path) -> None:
    root = _answered_docs_park(tmp_path)
    (root / _CHECKLIST).unlink()

    with pytest.raises(RecordError) as caught:
        _run_docs(tmp_path, root, [])

    assert str(caught.value) == _NO_CHECKLIST
    assert _prompts(tmp_path) == [_DOCS_PROMPT_BLOCK]

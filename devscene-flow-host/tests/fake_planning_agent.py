"""The rule this module exists to enforce: it stands in for the agent CLI a planning node session
runs, answering each call as the scripted planning agent named by its `--agent` would, and writes
only the paths its script names, the findings file its prompt names and the index its prompt names.

Run as `python fake_planning_agent.py <script.json> <argv…>`, where `<argv…>` is what
`ClaudeExecutor` passes. The script is a JSON object:
- `calls_log`: one compact JSON line is appended per call — `agent`, `prompt` (the `-p` value),
  `argv`, `VIRTUAL_ENV` and `PYTHONPATH` from the environment (`null` when unset), and `start` /
  `end` in `time.time_ns()`;
- `returns` (optional): agent name to a list of entries, the next unused one taken per call of
  that agent, in order; with none left the agent's default is used.
An entry is an object of optional keys: `return`, the return object; `captures`, an object of paths,
relative to the working directory, to the path each existing one is copied to before anything else;
`wait_for`, a path the session waits for, ending with exit 1 and no result after
`WAIT_DEADLINE_SECONDS` or once its parent has died; `sleep`, seconds slept before answering;
`no_init`, no `init` event; `is_error`, a result with `is_error`; `overloaded`, a result with
`is_error` whose text holds one of `host/session_stream.py` → `OVERLOAD_MARKERS`; `no_result`, a
session that ends with no result event; `denials`, how many refused calls the result reports;
`no_return_block`, a result text with no return block; `writes`, an object of paths, relative to the
working directory, to the text written there before answering; `deletes`, a list of such paths, each
file removed after the writes; `executables`, a list of such paths, each file then made executable;
`review_text`, the whole text of the `review_<n>.md` a flat review saves, in place of the one below,
or `null` for a review that saves none.
Both `overloaded` and `no_result` read as `undelivered`; such a session changes only the files of
its `writes`, `deletes` and `executables`.

The agent is read from `--agent <plugin>:<agent>`, and its `tools:` line from
`<--plugin-dir>/agents/<agent>.md`; the `init` event grants exactly those tools. The default
return is `_WRITER_DEFAULTS`' for a writer and `PASS` for a reviewer — an agent whose name holds
`reviewer`. What a reviewer saves on `PASS` and `FAIL` follows its prompt's lines:
- A branch review, `index_path: <path>`: no `review_<n>.md`. On `PASS`, unless the entry's `writes`
  names `<path>`, `drive_scripts.CLEAN_REVIEW_INDEX` is written there; a `FAIL`'s index is the
  script's to write. The return's `findings_file` or `index_path` is `<path>` as the prompt spells
  it.
- A flat review, `findings_folder: <dir>` and `iteration: <n>` with no `index_path:`:
  `<dir>review_<n>.md`, under the working directory, holding the entry's `review_text`, or without
  it the return's verdict line and, for `FAIL`, one Must Fix entry. The return's `findings_file` is
  that file's full path.
Either field is set only when the script left it out and the branch of
`<--plugin-dir>/schemas/<agent>.return.json` for the outcome declares it.

A `user-review-fix-plan-writer` with no scripted `return` also writes the plan index its prompt
names, whose readiness section has no entry so that no fix runs, `finding_1.md` in the folder
beside it and, when the prompt has a `Revision note: ` line, that note, each less the
paths the entry's `writes` names, and returns `returned` with one valid Must Fix.

`plant` writes a script under a directory and returns the command prefix that runs it.
"""

import fcntl
import json
import os
import re
import sys
import time
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path
from typing import Final

from drive_scripts import CLEAN_REVIEW_INDEX

_WRITER_DEFAULTS: Final[Mapping[str, Mapping[str, object]]] = {
    "task-plan-writer": {
        "outcome": "returned",
        "story_file": "story.md",
        "task_files_dir": "tasks/",
        "tasks_count": 1,
        "story_points_total": 1,
    },
    "ui-tests-plan-writer": {
        "outcome": "returned",
        "ui_test_index": "ui.md",
        "ui_test_files_dir": "ui/",
        "tests_count": 1,
    },
}
_FAIL_BODY: Final = "verdict: FAIL\n## Must Fix\n1. **f**\n   **Class:** c\n   **Failure:** x\n"
_FINDINGS_FOLDER: Final = "findings_folder: "
_ITERATION: Final = "iteration: "
_INDEX_PATH: Final = "index_path: "
_FIX_PLAN_WRITER: Final = "user-review-fix-plan-writer"
_FIX_PLAN_PATH: Final = re.compile(
    r"^(?:Write the user-review fix plan\..* Output: (\S+)\.$|Revise the fix plan at (\S+) per )",
    re.MULTILINE,
)
_REVISION_NOTE: Final = "Revision note: "
_FIX_PLAN_INDEX: Final = (
    "# User-review fix plan\n\n## Must Fix\n\n### 1. The finding\n\n"
    "## Phase 2 Readiness — Ordered Fix List\n"
)
_OVERLOADED_TEXT: Final = "API Error: 529"
WAIT_DEADLINE_SECONDS: Final = 60.0
_WAIT_POLL_SECONDS: Final = 0.02


def plant(directory: Path, script: Mapping[str, object]) -> tuple[str, ...]:
    path = directory / "script.json"
    path.write_text(json.dumps(dict(script)), encoding="utf-8")
    return (sys.executable, str(Path(__file__).resolve()), str(path))


def read_calls(calls_log: Path) -> list[dict[str, object]]:
    if not calls_log.exists():
        return []
    return [json.loads(line) for line in calls_log.read_text(encoding="utf-8").splitlines()]


@contextmanager
def _locked(path: Path) -> Iterator[None]:
    with path.open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


def _value(argv: list[str], flag: str) -> str:
    return argv[argv.index(flag) + 1]


def _tools(plugin_dir: Path, agent: str) -> list[str]:
    for line in (plugin_dir / "agents" / f"{agent}.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("tools:"):
            return [item.strip() for item in line[len("tools:") :].split(",") if item.strip()]
    return []


def _next_entry(script: Mapping[str, object], script_path: Path, agent: str) -> dict[str, object]:
    returns = script.get("returns")
    entries = returns.get(agent, []) if isinstance(returns, dict) else []
    cursor = script_path.parent / f"{script_path.name}.{agent}.cursor"
    with _locked(script_path.parent / f"{script_path.name}.lock"):
        used = int(cursor.read_text(encoding="ascii")) if cursor.exists() else 0
        cursor.write_text(str(used + 1), encoding="ascii")
    if isinstance(entries, list) and used < len(entries) and isinstance(entries[used], dict):
        return dict(entries[used])
    return {}


def _prompt_line(prompt: str, prefix: str) -> str | None:
    for line in prompt.splitlines():
        if line.startswith(prefix):
            return line[len(prefix) :].strip()
    return None


def _declares(plugin_dir: Path, agent: str, outcome: object, field: str) -> bool:
    schema = json.loads(
        (plugin_dir / "schemas" / f"{agent}.return.json").read_text(encoding="utf-8")
    )
    for branch in schema.get("oneOf", []):
        properties = branch.get("properties", {})
        if properties.get("outcome", {}).get("const") == outcome:
            return field in properties
    return False


def _write(relative: str, text: str) -> Path:
    path = Path.cwd() / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _write_fix_plan(entry: Mapping[str, object], prompt: str) -> dict[str, object]:
    named = _FIX_PLAN_PATH.search(prompt)
    if named is None:
        raise SystemExit("fake_planning_agent: the prompt names no fix plan")
    index = named.group(1) or named.group(2)
    folder = index.removesuffix(".md") + "/"
    texts = {index: _FIX_PLAN_INDEX, f"{folder}finding_1.md": "### 1. The finding\n"}
    note = _prompt_line(prompt, _REVISION_NOTE)
    if note is not None:
        texts[note] = "- The finding: revised\n"
    writes = entry.get("writes")
    for path, text in texts.items():
        if not (isinstance(writes, dict) and path in writes):
            _write(path, text)
    return {
        "outcome": "returned",
        "fix_plan_file": index,
        "fix_plan_dir": folder,
        "valid_must_fix": 1,
        "valid_should_fix": 0,
        "valid_nice_to_have": 0,
        "invalid": 0,
    }


def _answer(
    entry: Mapping[str, object], agent: str, prompt: str, plugin_dir: Path
) -> dict[str, object]:
    reviewer = "reviewer" in agent
    scripted = entry.get("return")
    if isinstance(scripted, dict):
        document = dict(scripted)
    elif agent == _FIX_PLAN_WRITER:
        document = _write_fix_plan(entry, prompt)
    elif reviewer:
        document = {"outcome": "PASS"}
    else:
        document = dict(_WRITER_DEFAULTS.get(agent, {"outcome": "returned"}))
    outcome = document.get("outcome")
    if not reviewer or outcome not in ("PASS", "FAIL"):
        return document
    index = _prompt_line(prompt, _INDEX_PATH)
    folder = _prompt_line(prompt, _FINDINGS_FOLDER)
    iteration = _prompt_line(prompt, _ITERATION)
    if index:
        writes = entry.get("writes")
        if outcome == "PASS" and not (isinstance(writes, dict) and index in writes):
            _write(index, CLEAN_REVIEW_INDEX)
        for field in ("findings_file", "index_path"):
            if field not in document and _declares(plugin_dir, agent, outcome, field):
                document[field] = index
    elif folder and iteration:
        default = "verdict: PASS\n" if outcome == "PASS" else _FAIL_BODY
        text = entry.get("review_text", default)
        relative = f"{folder}/review_{iteration}.md"
        path = Path.cwd() / relative if text is None else _write(relative, str(text))
        if "findings_file" not in document and _declares(
            plugin_dir, agent, outcome, "findings_file"
        ):
            document["findings_file"] = str(path)
    return document


def _wait_for(path: Path, parent: int) -> None:
    deadline = time.monotonic() + WAIT_DEADLINE_SECONDS
    while not path.exists():
        # A killed driver leaves its sessions running; this one must not outlive the test.
        if os.getppid() != parent:
            raise SystemExit("fake_planning_agent: the driver died while the session waited")
        if time.monotonic() > deadline:
            raise SystemExit(f"fake_planning_agent: {path} never appeared")
        time.sleep(_WAIT_POLL_SECONDS)


def _emit(event: Mapping[str, object]) -> None:
    sys.stdout.write(json.dumps(dict(event)) + "\n")
    sys.stdout.flush()


def main(arguments: list[str]) -> int:
    start = time.time_ns()
    parent = os.getppid()
    script_path = Path(arguments[0])
    loaded: object = json.loads(script_path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise SystemExit("fake_planning_agent: the script is not a JSON object")
    script: dict[str, object] = loaded
    argv = arguments[1:]
    agent = _value(argv, "--agent").partition(":")[2]
    plugin_dir = Path(_value(argv, "--plugin-dir"))
    prompt = _value(argv, "-p")
    entry = _next_entry(script, script_path, agent)

    captures = entry.get("captures")
    for source, target in captures.items() if isinstance(captures, dict) else ():
        if Path(source).exists():
            Path(target).write_bytes(Path(source).read_bytes())
    wait_for = entry.get("wait_for")
    if isinstance(wait_for, str):
        _wait_for(Path(wait_for), parent)
    sleep = entry.get("sleep")
    if isinstance(sleep, int | float):
        time.sleep(sleep)
    writes = entry.get("writes")
    for relative, text in writes.items() if isinstance(writes, dict) else ():
        _write(str(relative), str(text))
    deletes = entry.get("deletes")
    for relative in deletes if isinstance(deletes, list) else ():
        (Path.cwd() / str(relative)).unlink()
    executables = entry.get("executables")
    for relative in executables if isinstance(executables, list) else ():
        (Path.cwd() / str(relative)).chmod(0o755)
    session_id = f"fake-{agent}-{os.getpid()}"
    if not entry.get("no_init"):
        _emit(
            {
                "type": "system",
                "subtype": "init",
                "session_id": session_id,
                "tools": _tools(plugin_dir, agent),
            }
        )
    overloaded, no_result = bool(entry.get("overloaded")), bool(entry.get("no_result"))
    text = _OVERLOADED_TEXT if overloaded else "done"
    if not (overloaded or no_result):
        document = _answer(entry, agent, prompt, plugin_dir)
        if not entry.get("no_return_block"):
            text = f"done\n```json\n{json.dumps(document)}\n```"
    result: dict[str, object] = {
        "type": "result",
        "subtype": "success",
        "is_error": overloaded or bool(entry.get("is_error")),
        "result": text,
        "session_id": session_id,
        "total_cost_usd": 0.0,
    }
    denials = entry.get("denials")
    if isinstance(denials, int):
        result["permission_denials"] = [
            {"tool_name": "Bash", "tool_use_id": f"t-{n}", "tool_input": {}} for n in range(denials)
        ]
    if not no_result:
        _emit(result)

    calls_log = Path(str(script["calls_log"]))
    record = {
        "agent": agent,
        "prompt": prompt,
        "argv": argv,
        "VIRTUAL_ENV": os.environ.get("VIRTUAL_ENV"),
        "PYTHONPATH": os.environ.get("PYTHONPATH"),
        "start": start,
        "end": time.time_ns(),
    }
    with _locked(script_path.parent / f"{script_path.name}.lock"), calls_log.open("a") as log:
        log.write(json.dumps(record, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""The rule this module exists to enforce: every fake main checkout a planning drive runs in carries
the three scripts a drive calls there, each answering in the shape its real script states —
`commit-on-branch.sh` → **THE RETURN**, `push-branch.sh`'s header and `restore-run-copy.sh`'s
header — so a drive over the fakes differs from a real one only in what the fakes record.

- `return_block` is the bash a fake commit wrapper runs on its exit-0 path: it appends
  `commit-on-branch.sh` and the argv after `--repo <worktree>` to the record, ticks `- [ ] <id>.`
  in the worktree's ledger when the argv carries `--flip <id>`, as the wrapper does, and prints
  the full return block — `ledger_flipped:` the ticked `- [x] <id>.` line, else `none`.
- `plant_drive_scripts` plants executable `push-branch.sh` and `restore-run-copy.sh` under the
  checkout's `<scriptsDir>`; each appends its name and argv to the record, then prints the stdout
  `set_push_stdout` / `set_restore_stdout` last wrote — or, for the push, whatever a fake wrote
  at `push_stdout_path` — by default `push-branch.sh: pushed <branch> to origin` and
  `restored: none`. Both exit `0`.
- The record and the stdout files sit in a directory the caller names, outside the checkout, so
  they never show in its tree; `drive_record` reads the record in call order.
- `run_digest` is the `- graph-hash:` value of the named flows' graph files in the order given,
  computed here from the rule `records/graph_hash.py` states, so a ledger planted with
  `run_digest(flows, ("task_setup", "task_plan_writing"))` meets an `unchanged` graph-change gate
  and the drive commits no `graph-hash`.
- `plant_run_branch` makes the root a git repository on the run branch, with one empty commit and
  `git` isolated as `round_fixtures.py` → `git` runs it, and plants the task prompt at
  `<stateDir>/task_prompts/<branch>_task_prompt.md`, `stateDir` read from the planted
  `devscene.config.json`, so a drive passes its branch check and its setup row.

Deliberately not covered:
- A wrapper's own logging, failure and stop behaviour: each suite's wrapper keeps its own.
- Exit statuses other than `0` from the push and restore fakes: `tests/test_push_points.py` and
  `tests/test_drive_start.py` hold their mapping.
"""

import hashlib
import json
import shlex
from collections.abc import Sequence
from pathlib import Path
from typing import Final

from round_fixtures import git

CONFIG_FILE: Final = "devscene.config.json"
PUSH_SCRIPT: Final = "push-branch.sh"
RESTORE_SCRIPT: Final = "restore-run-copy.sh"
RESTORED_NONE: Final = "restored: none\n"
_RECORD: Final = "drive-scripts.log"
_PUSH_OUT: Final = "push-branch.out"
_RESTORE_OUT: Final = "restore-run-copy.out"
_SHA: Final = "0123456789abcdef0123456789abcdef01234567"


def pushed(branch: str) -> str:
    return f"push-branch.sh: pushed {branch} to origin\n"


def return_block(ledger: str, record_dir: Path) -> str:
    record = shlex.quote(str(record_dir / _RECORD))
    return (
        'flip=""\n'
        'previous=""\n'
        'for word in "$@"; do\n'
        '  if [ "$previous" = --flip ]; then flip="$word"; fi\n'
        '  previous="$word"\n'
        "done\n"
        f"printf '%s\\n' \"commit-on-branch.sh ${{*:3}}\" >>{record}\n"
        f'ledger="$2"/{shlex.quote(ledger)}\n'
        "flipped=none\n"
        'if [ -n "$flip" ] && [ -f "$ledger" ]; then\n'
        r'  sed "s/^- \[ \] $flip\./- [x] $flip./" "$ledger" >"$ledger.fake"'
        "\n"
        '  mv "$ledger.fake" "$ledger"\n'
        r'  line="$(grep -m 1 "^- \[x\] $flip\." "$ledger" || true)"'
        "\n"
        '  if [ -n "$line" ]; then flipped="$line"; fi\n'
        "fi\n"
        f"printf 'commit_sha: %s\\n' {_SHA}\n"
        "printf 'subject: chore: fake planning commit\\n'\n"
        "printf 'files_committed: 1\\n'\n"
        "printf 'plan_flipped: none\\n'\n"
        "printf 'ledger_flipped: %s\\n' \"$flipped\"\n"
        "printf 'pushed: no\\n'\n"
    )


def _plant_script(bin_dir: Path, name: str, record_dir: Path, out: str) -> Path:
    script = bin_dir / name
    script.parent.mkdir(parents=True, exist_ok=True)
    record = shlex.quote(str(record_dir / _RECORD))
    script.write_text(
        "#!/usr/bin/env bash\n"
        f"printf '%s\\n' \"{name} $*\" >>{record}\n"
        f"cat {shlex.quote(str(record_dir / out))}\n"
        "exit 0\n",
        encoding="utf-8",
    )
    script.chmod(0o755)
    return script


def plant_drive_scripts(bin_dir: Path, record_dir: Path, *, branch: str) -> None:
    record_dir.mkdir(parents=True, exist_ok=True)
    if not (record_dir / _PUSH_OUT).exists():
        set_push_stdout(record_dir, pushed(branch))
    if not (record_dir / _RESTORE_OUT).exists():
        set_restore_stdout(record_dir, RESTORED_NONE)
    _plant_script(bin_dir, PUSH_SCRIPT, record_dir, _PUSH_OUT)
    _plant_script(bin_dir, RESTORE_SCRIPT, record_dir, _RESTORE_OUT)


def push_stdout_path(record_dir: Path) -> Path:
    return record_dir / _PUSH_OUT


def set_push_stdout(record_dir: Path, text: str) -> None:
    push_stdout_path(record_dir).write_text(text, encoding="utf-8")


def set_restore_stdout(record_dir: Path, text: str) -> None:
    (record_dir / _RESTORE_OUT).write_text(text, encoding="utf-8")


def run_digest(flows: Path, flows_in_order: Sequence[str]) -> str:
    digest = hashlib.sha256()
    for flow in flows_in_order:
        parsed = json.loads((flows / (flow + ".graph.json")).read_text(encoding="utf-8"))
        canonical = json.dumps(parsed, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        digest.update(flow.encode("utf-8") + b"\n" + canonical.encode("utf-8") + b"\n")
    return "sha256:" + digest.hexdigest()


def plant_run_branch(root: Path, branch: str) -> None:
    git(root, "init", "-q", "-b", branch)
    git(root, "commit", "-q", "--allow-empty", "-m", "fixture: run branch")
    config = json.loads((root / CONFIG_FILE).read_text(encoding="utf-8"))
    prompt = root / config.get("stateDir", "devscene") / "task_prompts" / f"{branch}_task_prompt.md"
    prompt.parent.mkdir(parents=True, exist_ok=True)
    prompt.write_text("# Task prompt\n", encoding="utf-8")


def drive_record(record_dir: Path) -> list[str]:
    record = record_dir / _RECORD
    return record.read_text(encoding="utf-8").splitlines() if record.exists() else []

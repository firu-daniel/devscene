"""The rule this module exists to enforce: every fake main checkout a planning drive runs in carries
the four scripts a drive calls there, each answering in the shape its real script states —
`commit-on-branch.sh` → **THE RETURN**, `push-branch.sh`'s, `restore-run-copy.sh`'s and
`prompt-injection-screen.sh`'s headers — so a drive over the fakes differs from a real one only in
what the fakes record.

- `return_block` is the bash a fake commit wrapper runs on its exit-0 path: it appends
  `commit-on-branch.sh` and the argv after `--repo <worktree>` to the record, ticks `- [ ] <id>.`
  in the worktree's ledger when the argv carries `--flip <id>`, as the wrapper does, and prints
  the full return block — `ledger_flipped:` the ticked `- [x] <id>.` line, else `none`.
- `plant_drive_scripts` plants executable `push-branch.sh` and `restore-run-copy.sh` under the
  checkout's `<scriptsDir>`; each appends its name and argv to the record, then prints the stdout
  `set_push_stdout` / `set_restore_stdout` last wrote — or, for the push, whatever a fake wrote
  at `push_stdout_path` — by default `push-branch.sh: pushed <branch> to origin` and
  `restored: none`. Both exit `0`. It plants the screen script too, with `plan: clear`.
- `plant_screen_script` plants an executable fake `prompt-injection-screen.sh` under the
  checkout's `<scriptsDir>`, printing per verb the stdout and exiting with the status it was given,
  every `{path}` in the text replaced by the call's `--path`; a `verdict` call first removes its
  `--verdict-file`, relative to `--repo`, as the real script does. It appends
  `prompt-injection-screen.sh <verb>` and the argv after `--repo <worktree>` to its own record,
  read by `screen_record`, never to `drive_record`'s, so a suite asserting the drive record's
  exact sequence sees no screen line.
- The record and the stdout files sit in a directory the caller names, outside the checkout, so
  they never show in its tree; `drive_record` reads the record in call order.
- `run_digest` is the `- graph-hash:` value of the named flows' graph files in the order given,
  computed here from the rule `records/graph_hash.py` states, so a ledger planted with
  `run_digest(flows, ("task_setup", "task_plan_writing", "task_implementation",
  "task_parity_review", "task_architecture_review", "task_branch_review"))` meets an
  `unchanged` graph-change gate and the drive commits no `graph-hash`.
- `plant_finished_story_index` plants `<stateDir>/story_plans/<branch>_story_plan.md` holding
  `FINISHED_STORY_INDEX`, one readiness entry, `[x]`, so a drive whose ledger carries `A` `[x]`
  finds the implementation row resolved and runs no unit. A drive that walks planning plants it
  from its commit wrapper's `task-plan` call instead (`finished_index_on_task_plan`), since a story
  index present before the walk is read as a plan already written.
- `plant_clean_review_indexes` plants `CLEAN_REVIEW_INDEX`, a review index listing no finding, at
  the architecture-review, code-review and skeptic-review index paths under `<stateDir>`, and
  returns them relative to the root: a ledger that marks a review resolved has that review's
  index committed.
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
SCREEN_SCRIPT: Final = "prompt-injection-screen.sh"
SCREEN_SHA: Final = "ab" * 32
PLAN_CLEAR: Final = "plan: clear"
PARK_DISCARDED: Final = "discarded: devscene/clarifications/feat_x/answer_1.md"
VERDICT_SAFE: Final = "verdict: SAFE {path} sha256 " + SCREEN_SHA
_RECORD: Final = "drive-scripts.log"
_SCREEN_RECORD: Final = "screen-script.log"
_PUSH_OUT: Final = "push-branch.out"
_RESTORE_OUT: Final = "restore-run-copy.out"
_SHA: Final = "0123456789abcdef0123456789abcdef01234567"
FINISHED_STORY_INDEX: Final = (
    "# Story\n\n## Phase 2 Readiness — Ordered Fix List\n\n1. [x] **Task 1** — t1\n"
)
CLEAN_REVIEW_INDEX: Final = (
    "# Review\n"
    "\n"
    "## Context\n"
    "\n"
    "The review found nothing to fix.\n"
    "\n"
    "## Phase 2 Readiness — Ordered Fix List\n"
    "\n"
    "No findings.\n"
)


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
    plant_screen_script(bin_dir, record_dir)


def _verb_case(verb: str, stdout: str, status: int) -> str:
    return f"  {verb}) out={shlex.quote(stdout.rstrip(chr(10)))}; rc={status} ;;\n"


def plant_screen_script(
    bin_dir: Path,
    record_dir: Path,
    *,
    plan: str = PLAN_CLEAR,
    plan_exit: int = 0,
    park: str = PARK_DISCARDED,
    park_exit: int = 0,
    verdict: str = VERDICT_SAFE,
    verdict_exit: int = 0,
) -> Path:
    script = bin_dir / SCREEN_SCRIPT
    script.parent.mkdir(parents=True, exist_ok=True)
    record_dir.mkdir(parents=True, exist_ok=True)
    record = shlex.quote(str(record_dir / _SCREEN_RECORD))
    script.write_text(
        "#!/usr/bin/env bash\n"
        f"printf '%s\\n' \"{SCREEN_SCRIPT} $1 ${{*:4}}\" >>{record}\n"
        'repo="$3"\n'
        'path=""\n'
        'verdict_file=""\n'
        'previous=""\n'
        'for word in "$@"; do\n'
        '  if [ "$previous" = --path ]; then path="$word"; fi\n'
        '  if [ "$previous" = --verdict-file ]; then verdict_file="$word"; fi\n'
        '  previous="$word"\n'
        "done\n"
        'case "$1" in\n'
        + _verb_case("plan", plan, plan_exit)
        + _verb_case("park", park, park_exit)
        + _verb_case("verdict", verdict, verdict_exit)
        + "  *) echo \"prompt-injection-screen: unknown verb '$1'\" >&2; exit 2 ;;\n"
        "esac\n"
        'if [ "$1" = verdict ] && [ -n "$verdict_file" ]; then\n'
        '  case "$verdict_file" in\n'
        '    /*) rm -f "$verdict_file" ;;\n'
        '    *) rm -f "$repo/$verdict_file" ;;\n'
        "  esac\n"
        "fi\n"
        "token='{path}'\n"
        'out="${out//$token/$path}"\n'
        'if [ -n "$out" ]; then printf \'%s\\n\' "$out"; fi\n'
        'exit "$rc"\n',
        encoding="utf-8",
    )
    script.chmod(0o755)
    return script


def screen_record(record_dir: Path) -> list[str]:
    record = record_dir / _SCREEN_RECORD
    return record.read_text(encoding="utf-8").splitlines() if record.exists() else []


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


def plant_finished_story_index(root: Path, branch: str) -> None:
    config = json.loads((root / CONFIG_FILE).read_text(encoding="utf-8"))
    index = root / config.get("stateDir", "devscene") / "story_plans" / f"{branch}_story_plan.md"
    index.parent.mkdir(parents=True, exist_ok=True)
    index.write_text(FINISHED_STORY_INDEX, encoding="utf-8")


def plant_clean_review_indexes(root: Path, branch: str) -> tuple[str, ...]:
    config = json.loads((root / CONFIG_FILE).read_text(encoding="utf-8"))
    state_dir = config.get("stateDir", "devscene")
    indexes = (
        f"{state_dir}/architecture_branch_reviews/{branch}_arch_review.md",
        f"{state_dir}/code_reviews/{branch}_code_review.md",
        f"{state_dir}/skeptic_reviews/{branch}_skeptic_review.md",
    )
    for relative in indexes:
        index = root / relative
        index.parent.mkdir(parents=True, exist_ok=True)
        index.write_text(CLEAN_REVIEW_INDEX, encoding="utf-8")
    return indexes


def finished_index_on_task_plan(index: str) -> str:
    """Bash for a fake commit wrapper, ahead of `return_block`: on `--artifact task-plan` it writes
    `FINISHED_STORY_INDEX` at `index`, relative to the `--repo` worktree."""
    target = '"$2"/' + shlex.quote(index)
    return (
        'if [ "$4" = task-plan ]; then\n'
        f'  mkdir -p "$(dirname {target})"\n'
        f"  printf '%s' {shlex.quote(FINISHED_STORY_INDEX)} >{target}\n"
        "fi\n"
    )


def drive_record(record_dir: Path) -> list[str]:
    record = record_dir / _RECORD
    return record.read_text(encoding="utf-8").splitlines() if record.exists() else []

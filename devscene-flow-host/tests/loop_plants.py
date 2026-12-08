"""The rule this module exists to enforce: a loop drive's fake checkout carries what a real one
does for row `A` — `devscene.config.json` with one `general` layer, a readiness index of `Task`
entries, each entry's detail file with its `### Task <k> — <title>` heading, and the main
checkout's `commit-on-branch.sh`, `push-branch.sh` and `restore-run-copy.sh` under `scriptsDir`
`bin` — so a drive over it differs from a real one only in what the fakes record.

- `plant_loop_repo(root, ids)` plants every `id` as an open entry tagged `general`.
- `plant_unit_wrapper(root)` plants a commit wrapper that appends its argv after `--repo
  <worktree>` to `bin/calls.log`, ticks the `--id` entry in the `--plan` file, as the wrapper
  does, and prints `commit-on-branch.sh` → **THE RETURN**'s `commit_sha:`, `subject:` and
  `plan_flipped:` lines, exiting `0`; the push and restore scripts are `drive_scripts.py`'s. The
  tick matches the entry's `**<Word> <id>**` whatever its word.
- `plant_review_wrapper(root, ledger)` plants `plant_unit_wrapper`'s, then replaces its commit
  wrapper with one that runs the tick for `--unit review_item` and
  `drive_scripts.return_block` over the repo-relative `ledger` for every other call.
- `TASK_ROW` is row `A` with per-unit review off.

Deliberately not covered:
- A wrapper's failure, hold and stop behaviour: no loop-run case needs one.
"""

import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Final

from devscene_flow_host.host.entry_loop import LoopRow
from drive_scripts import plant_drive_scripts, return_block

BRANCH: Final = "feat_x"
INDEX: Final = "state/story_plans/feat_x_story_plan.md"
SHA: Final = "0123456789abcdef0123456789abcdef01234567"
TASK_ROW: Final = LoopRow(
    row="A",
    index="{state_dir}/story_plans/{branch}_story_plan.md",
    detail_file="{state_dir}/task_plans/{branch}/task_{k}_plan.md",
    word="Task",
    heading_in_index=False,
    commit_unit="task",
    findings_folder=None,
    review_first_line="Review the in-progress task.",
    unit_label="Task {k}",
)
_TICK: Final = """import pathlib, re, sys
args = sys.argv[1:]
value = {args[i]: args[i + 1] for i in range(0, len(args) - 1) if args[i].startswith("--")}
here = pathlib.Path(sys.argv[0]).parent
with (here / "calls.log").open("a") as log:
    log.write(" ".join(args[2:]) + "\\n")
plan = pathlib.Path(value["--repo"]) / value["--plan"]
lines = plan.read_text().split("\\n")
entry = re.escape(value["--id"])
pattern = re.compile(r"([0-9]+\\. )\\[ \\]( \\*\\*[A-Za-z]+ " + entry + r"\\*\\* — )")
flipped = "none"
for index, line in enumerate(lines):
    if pattern.match(line):
        lines[index] = pattern.sub(r"\\1[x]\\2", line, count=1)
        flipped = lines[index]
        break
plan.write_text("\\n".join(lines))
print("commit_sha: " + (here / "sha.txt").read_text())
print("subject: feat: Task " + value["--id"])
print("plan_flipped: " + flipped)
"""


def records(root: Path) -> Path:
    return root.parent / "scripts"


def plant_loop_repo(root: Path, ids: Sequence[str]) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "devscene.config.json").write_text(
        json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": "state",
                "scriptsDir": "bin",
                "layers": [{"name": "general", "path": ".", "conventions": "g.md"}],
            }
        ),
        encoding="utf-8",
    )
    index = root / INDEX
    index.parent.mkdir(parents=True, exist_ok=True)
    entries = [f"{n}. [ ] **Task {k}** — t{k} _(layer: general)_" for n, k in enumerate(ids, 1)]
    index.write_text(
        "# Story\n\n## Phase 2 Readiness — Ordered Fix List\n\n" + "\n".join(entries) + "\n",
        encoding="utf-8",
    )
    details = root / "state" / "task_plans" / BRANCH
    details.mkdir(parents=True, exist_ok=True)
    for k in ids:
        (details / f"task_{k}_plan.md").write_text(f"### Task {k} — t{k}\n", encoding="utf-8")


def plant_unit_wrapper(root: Path) -> Path:
    bin_dir = root / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    (bin_dir / "tick.py").write_text(_TICK, encoding="utf-8")
    (bin_dir / "sha.txt").write_text(SHA, encoding="utf-8")
    wrapper = bin_dir / "commit-on-branch.sh"
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        f'exec "{sys.executable}" "$here/tick.py" "$@"\n',
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    plant_drive_scripts(bin_dir, records(root), branch=BRANCH)
    return wrapper


def plant_review_wrapper(root: Path, ledger: str) -> Path:
    wrapper = plant_unit_wrapper(root)
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        'if [ "$4" = review_item ]; then\n'
        f'  exec "{sys.executable}" "$here/tick.py" "$@"\n'
        "fi\n" + return_block(ledger, records(root)),
        encoding="utf-8",
    )
    return wrapper


def wrapper_calls(root: Path) -> list[str]:
    log = root / "bin" / "calls.log"
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

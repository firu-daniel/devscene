"""Whether the run's push is held, and the one question that asks for a push by hand.

The rule:
- `held_push_paths` returns the workflow files of a held push, `()` when no push is held. It reads
  `unpushed_workflow_paths` first, and with none makes no push call and narrates nothing, unless
  `confirm` is set: a push by hand from the run copy leaves the main checkout's ref stale, so the
  call is made even with no local path. Otherwise it runs `push_branch`, whose script refreshes a
  stale remote ref: `held` returns its paths, or the local ones when it lists none; `pushed`
  narrates `publish: pushed` and `failed` narrates `publish: <line>`, both returning `()`, since a
  push that fails for another reason stops no run; `gone` and `refused` raise `PushPointError`.
- `park_held_push` writes one question through `write_park`, raised by `HELD_PUSH_RAISER`, and
  narrates `run_exits.PARKED_LINE`. While any question of the branch is open it writes nothing and
  narrates `run_exits.STILL_PARKED_LINE` with the open questions' origins, a question's path where
  it names none.
- The body is `held_push_templates/held_push.md`, read through `importlib.resources` less its one
  trailing newline, its `<…>` tokens replaced in one pass, each path one line that UTF-8 can encode.
- `answered_held_push` is the indices of the answered pairs raised by exactly `HELD_PUSH_RAISER`
  and `RAISED_BY_SUFFIX`, ascending.

Deliberately not covered:
- Which stop a held push becomes: its caller's.
- Archiving the answer: the watcher's.
"""

import asyncio
import functools
from collections.abc import Callable, Sequence
from importlib.resources import files
from pathlib import Path
from typing import Final

from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.host.push_points import (
    HELD_PUSH_RAISER,
    PUBLISH_GONE,
    PUBLISH_REFUSED,
    PushPointError,
    push_branch,
    push_script_path,
)
from devscene_flow_host.host.run_exits import PARKED_LINE, STILL_PARKED_LINE
from devscene_flow_host.host.run_records import RAISED_BY_SUFFIX, write_park
from devscene_flow_host.records.clarifications import (
    CLARIFICATIONS_DIRECTORY,
    read_answered_pairs,
    read_open_questions,
)
from devscene_flow_host.records.git_tracked import unpushed_workflow_paths
from devscene_flow_host.records.text import encodable_line

HELD_PUSH_TEMPLATE_DIRECTORY: Final = "held_push_templates"
HELD_PUSH_TEMPLATE: Final = "held_push.md"
HELD_PUSH_TITLE: Final = "Commits that change a workflow file need a push by hand"


async def held_push_paths(
    main_repo: Path,
    worktree: Path,
    narrate: Callable[[str], None],
    *,
    confirm: bool = False,
) -> tuple[str, ...]:
    local = await asyncio.to_thread(unpushed_workflow_paths, worktree)
    if not local and not confirm:
        return ()
    result = await push_branch(push_script_path(main_repo), worktree)
    if result.kind == "held":
        return result.held_paths or local
    if result.kind == "gone":
        raise PushPointError(PUBLISH_GONE.format(line=result.line))
    if result.kind == "refused":
        raise PushPointError(PUBLISH_REFUSED.format(line=result.line))
    narrate("publish: pushed" if result.kind == "pushed" else f"publish: {result.line}")
    return ()


def park_held_push(
    *,
    repo_root: Path,
    state_dir: str,
    branch: str,
    paths: Sequence[str],
    narrate: Callable[[str], None],
) -> None:
    standing = read_open_questions(repo_root, state_dir, branch)
    if standing:
        origins = dict.fromkeys(
            (question.raised_by or question.question).removesuffix(RAISED_BY_SUFFIX)
            for question in standing
        )
        narrate(STILL_PARKED_LINE.format(branch=branch, nodes=", ".join(origins)))
        return
    listed = "\n".join(encodable_line(path) for path in paths)
    write_park(
        repo_root,
        state_dir,
        branch,
        raised_by=HELD_PUSH_RAISER,
        title=HELD_PUSH_TITLE,
        body=render_loop_template(_template(), {"paths": listed, "branch": branch}),
    )
    directory = f"{state_dir}/{CLARIFICATIONS_DIRECTORY}/{branch}"
    narrate(PARKED_LINE.format(branch=branch, directory=directory))


def answered_held_push(repo_root: Path, state_dir: str, branch: str) -> tuple[int, ...]:
    origin = HELD_PUSH_RAISER + RAISED_BY_SUFFIX
    pairs = read_answered_pairs(repo_root, state_dir, branch)
    return tuple(pair.index for pair in pairs if pair.raised_by == origin)


@functools.cache
def _template() -> str:
    resource = files("devscene_flow_host.host") / HELD_PUSH_TEMPLATE_DIRECTORY / HELD_PUSH_TEMPLATE
    return resource.read_bytes().decode("utf-8").removesuffix("\n")

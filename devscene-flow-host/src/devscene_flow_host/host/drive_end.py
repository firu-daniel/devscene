"""`end_drive`: what a drive on any engine does after its last row, whichever command drove it.

The rule:
- An outcome other than `handed_off` is returned as it is, with no step run.
- After a hand-off, three steps in this order: `held_push_paths`, since the pushes of the caller's
  own last commits may be held and no row follows to notice; `run_end_of_run_step`; and, only when
  that step passed, `held_push_paths` again, for the fixes it committed.
- A check that finds a held push asks for it through `park_held_push` and is `park`; the first one
  then runs no end-of-run check. After a step that parked, the next drive's start finds the held
  push.
- The step's `consumed` joins the outcome's, without duplicates, whether it passed or parked.
- **Nothing that writes a file on the branch may run after the step**: the one file written after it
  is a held push's question, under the ignored clarifications directory.
- `users_checkout` and `own_changes` reach the step as given. With both, a file the run itself left
  uncommitted, which `own_changes` answers, does not hold up a first fix; without `own_changes`
  every uncommitted change counts as the user's.
- The two checks narrate through `drive_narrate`, the step through `checks_narrate`.

Deliberately not covered:
- STOP and PAUSE: neither is read here.
- A `PushPointError` of a check, which propagates.
- The commits before it, the exit status and what is printed: the command's.
- What the step checks, fixes, commits and asks: `host/end_of_run_step.py`'s.
"""

from collections.abc import Callable, Mapping
from dataclasses import replace
from pathlib import Path

from devscene_flow_host.host.end_of_run_step import EndOfRunRequest, run_end_of_run_step
from devscene_flow_host.host.engine_run import EngineOutcome
from devscene_flow_host.host.held_push import held_push_paths, park_held_push


async def end_drive(
    outcome: EngineOutcome,
    *,
    worktree: Path,
    main_repo: Path,
    state_dir: str,
    branch: str,
    environ: Mapping[str, str],
    drive_narrate: Callable[[str], None],
    checks_narrate: Callable[[str], None],
    users_checkout: bool = False,
    own_changes: Callable[[], tuple[str, ...]] | None = None,
) -> EngineOutcome:
    """`users_checkout` and `own_changes` are `EndOfRunRequest`'s: the user works in `worktree`, and
    the paths there that the run itself left uncommitted."""

    async def parked_at_held_push() -> bool:
        paths = await held_push_paths(main_repo, worktree, drive_narrate)
        if paths:
            park_held_push(
                repo_root=worktree,
                state_dir=state_dir,
                branch=branch,
                paths=paths,
                narrate=drive_narrate,
            )
        return bool(paths)

    if outcome.kind != "handed_off":
        return outcome
    if await parked_at_held_push():
        return EngineOutcome("park", consumed=outcome.consumed)
    step = await run_end_of_run_step(
        EndOfRunRequest(
            worktree=worktree,
            main_repo=main_repo,
            state_dir=state_dir,
            branch=branch,
            environ=environ,
            narrate=checks_narrate,
            users_checkout=users_checkout,
            own_changes=own_changes,
        )
    )
    consumed = tuple(dict.fromkeys((*outcome.consumed, *step.consumed)))
    if step.kind == "park" or await parked_at_held_push():
        return EngineOutcome("park", consumed=consumed)
    return replace(outcome, consumed=consumed)

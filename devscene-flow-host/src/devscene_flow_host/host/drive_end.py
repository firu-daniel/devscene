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
- **Nothing that writes a file on the branch may run after the step**: the files written after it
  are a held push's question, under the ignored clarifications directory, and the round's checks
  record, under the ignored walk-state directory.
- `ends_round` says that the drive ends a user-review round. With it:
  - and `users_checkout`, a record of an older run's fix (`left_by_an_older_run`) is cleared under
    `RefusalStore`'s lock before the step, which would else commit what the user changed since as
    that fix's. Without `users_checkout` it is kept;
  - `note_checks_passed` runs last, and at no park. Its `OSError` or `RecordError` is ignored: a
    newer review file then waits for one more call.
- `users_checkout` and `own_changes` reach the step as given. With both, a file the run itself left
  uncommitted, which `own_changes` answers, does not hold up a first fix; without `own_changes`
  every uncommitted change counts as the user's.
- The two checks narrate through `drive_narrate`, the step through `checks_narrate`.

Deliberately not covered:
- STOP and PAUSE: neither is read here.
- A `PushPointError` of a check, and an `OSError` or a `RecordError` of clearing an older run's
  record: each propagates.
- Whether the drive ends a round: the caller's.
- The commits before it, the exit status and what is printed: the command's.
- What the step checks, fixes, commits and asks: `host/end_of_run_step.py`'s.
"""

import contextlib
from collections.abc import Callable, Mapping
from dataclasses import replace
from pathlib import Path

from devscene_flow_host.host.end_of_run_record import EndOfRunRecord, left_by_an_older_run
from devscene_flow_host.host.end_of_run_step import EndOfRunRequest, run_end_of_run_step
from devscene_flow_host.host.engine_run import EngineOutcome
from devscene_flow_host.host.held_push import held_push_paths, park_held_push
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.round_at_work import note_checks_passed
from devscene_flow_host.records.errors import RecordError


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
    ends_round: bool = False,
) -> EngineOutcome:
    """`users_checkout` and `own_changes` are `EndOfRunRequest`'s: the user works in `worktree`, and
    the paths there that the run itself left uncommitted. `ends_round` is whether the drive ends a
    user-review round."""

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
    if ends_round and users_checkout:
        with RefusalStore(worktree, state_dir, branch).lock():
            if left_by_an_older_run(worktree, state_dir, branch):
                EndOfRunRecord(worktree, state_dir, branch).clear()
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
    if ends_round:
        with contextlib.suppress(OSError, RecordError):
            note_checks_passed(worktree, state_dir, branch)
    return replace(outcome, consumed=consumed)

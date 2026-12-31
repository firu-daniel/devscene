"""What a time check is made of: the job's deadline, the seconds a set is estimated to need, and
which pending sets are stopping points.

The rule:
- The deadline is `HARNESS_JOB_DEADLINE_EPOCH` when it is a non-empty run of ASCII decimal
  digits; anything else, unset included, is no deadline. Its writer is
  `cli/templates/github/workflows/devscene-run.yml`, which sets it to the job's start plus the
  step timeout on hosted and self-hosted runners alike.
- `DISPATCH_SECONDS` is the measured 95th percentile of a sub-agent dispatch, 15.5 minutes,
  rounded up to the whole minute (that workflow's *THE SELF-PAUSE POINT, MEASURED* comment).
  `CALL_SECONDS` is an allowance, not a measurement.
- A set needs `ceil(dispatches / max_concurrent) * DISPATCH_SECONDS`, plus `CALL_SECONDS` when any
  member is a `Call` whose `function` is not in the rule's exempt set; a set of only exempt calls
  needs 0 seconds. The exempt set is a property of the function's registration, not of its node:
  the estimate is the host's, and GraphScene learns only the pending set
  (`docs/flow-graph-walker.md` → `### The boundary time check and the per-entry loop`).
- `TimeBudget.fits` is `clock() + seconds <= deadline`, and always true with no deadline.
- A `BoundaryRule` returns `None` for a set that is not a stopping point, where PAUSE and the time
  check wait, and otherwise the seconds that set, or the unit it starts, needs. `EverySet` makes
  every set a stopping point, exempt sets included, so PAUSE is still asked of them.

Deliberately not covered:
- Reading anything but the environment mapping handed in: `FileRunSignals`
  (`host/run_control.py`) consumes this module, never the reverse.
- The loop row's own rule, which stops only at a unit's start.
- A time stop in the middle of an exempt call: it is left to the hosted self-pause backstop.
"""

import math
import re
import time
from collections.abc import Callable, Mapping, Sequence
from typing import Final, Protocol

from graphscene import Call, Dispatch

DEADLINE_ENV: Final = "HARNESS_JOB_DEADLINE_EPOCH"
DISPATCH_SECONDS: Final = 960.0
CALL_SECONDS: Final = 60.0
TIME_STOP_DETAIL: Final = "{needed}s needed, {left}s left before {variable}"


def read_deadline(environ: Mapping[str, str]) -> int | None:
    value = environ.get(DEADLINE_ENV)
    if value is None or re.fullmatch(r"[0-9]+", value) is None:
        return None
    return int(value)


class TimeBudget:
    def __init__(self, deadline: int | None, *, clock: Callable[[], float] = time.time) -> None:
        self._deadline = deadline
        self._clock = clock

    def fits(self, seconds: float) -> bool:
        if self._deadline is None:
            return True
        return self._clock() + seconds <= self._deadline

    def detail(self, seconds: float) -> str:
        if self._deadline is None:
            raise ValueError("no deadline: a time stop is never asked for its detail")
        return TIME_STOP_DETAIL.format(
            needed=math.ceil(seconds),
            left=math.floor(max(0.0, self._deadline - self._clock())),
            variable=DEADLINE_ENV,
        )


def set_seconds(
    pending: Sequence[Dispatch | Call],
    max_concurrent: int,
    exempt: frozenset[str] = frozenset(),
) -> float:
    dispatches = sum(1 for member in pending if isinstance(member, Dispatch))
    seconds = math.ceil(dispatches / max_concurrent) * DISPATCH_SECONDS
    if any(isinstance(member, Call) and member.function not in exempt for member in pending):
        seconds += CALL_SECONDS
    return seconds


class BoundaryRule(Protocol):
    def seconds(self, pending: Sequence[Dispatch | Call]) -> float | None: ...


class EverySet:
    def __init__(self, max_concurrent: int, *, exempt: frozenset[str] = frozenset()) -> None:
        self._max_concurrent = max_concurrent
        self._exempt = exempt

    def seconds(self, pending: Sequence[Dispatch | Call]) -> float | None:
        return set_seconds(pending, self._max_concurrent, self._exempt)

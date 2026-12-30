"""GraphScene's `RunSignals` and `DispatchCounter` over the harness's files, the kill switch,
the planning run's `ExecutionLimits`, and whether this process runs in a GitHub job.

The rule:
- `FileRunSignals` answers STOP as `<stateDir>/STOP` existing and PAUSE as `<stateDir>/PAUSE`
  existing, re-read on every call and never cached, as `pd_stop_present` and `pd_run_set` read them
  (`cli/templates/scripts/lib/planning-driver-lib.sh`, retired and readable in that file's
  history). `pause_requested(pending)` answers, in order: `False` when its `BoundaryRule` returns
  `None` for the set (default `EverySet(MAX_CONCURRENT_DISPATCHES)`); `True` when PAUSE exists;
  `True` when a `TimeBudget` is given, the set is not exempt, and its seconds do not fit;
  otherwise `False`. The first stopping point it answers is exempt, and consumed whatever the
  answer, so a row's first set always goes out; with `first_exempt=False` none is exempt.
  `halted_by` (`"pause"` or `"budget"`) and `time_stop` (`TimeBudget.detail`, a budget stop only)
  are `None` until a `True` answer.
- `kill_switch_present` is `<stateDir>/AUTONOMOUS_STOP` existing in the **main** checkout, its
  `stateDir` read from that checkout's `devscene.config.json`, as `pd_main` read
  `hr_state_path "$PD_MAIN_REPO" AUTONOMOUS_STOP`.
- `KillSwitchSignals` is `FileRunSignals` whose `stop_requested` is also true while
  `kill_switch_present(main_repo)`; `halted_by`, `time_stop` and `pause_requested` pass through.
- `FileDispatchCounter` keeps its total in `<stateDir>/.dispatch_counter` as one decimal line.
  `reset` writes `0\\n`, as `pd_main` did at each drive; `increment` writes `total + 1` whole,
  through a temporary file in the same directory and `os.replace`, and returns it. A missing or
  non-decimal counter file is a `RecordError` naming it.
- `planning_limits` fixes every limit but the backoff, which it reads from `PD_BACKOFF_SECS` at
  call time. It sets no dispatch cap: the driver has no session-wide cap, and each loop keeps its
  own, the graph's `iteration` counter cap.
- `capped_seconds` is the one reader of a seconds override: a variable unset, empty or not a run of
  decimal digits is `cap`, a larger value is capped to it, and `0` is `0`. Each override it reads
  is test-only, an environment value rather than a `devscene.config.json` key because it exists
  only so test suites need not wait; a real run never sets one.
- `backoff_seconds` reads `PD_BACKOFF_SECS` through it, capped at 60, as `pd_backoff` read it; `0`
  is no backoff.
- `in_job` is whether `HARNESS_JOB_MODE` is exactly `1`, as the watcher reads it, in the environment
  given or, with none, in `os.environ` at call time.

Deliberately not covered:
- Halting on a signal: GraphScene's `clear_set`.
- What a halt does afterwards — the narration, the pause files, the partial commit:
  `host/run_exits.py`; what a time stop does afterwards is the row's exit code.
- Which sets a row treats as stopping points: the caller's `BoundaryRule`.

`MAX_CONCURRENT_DISPATCHES` is a flow-host constant, not a `devscene.config.json` key, because the
flow host is the harness's own implementation of its flows; GraphScene's default of 10 is for hosts
that set none.
"""

import contextlib
import os
import re
import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path, PurePosixPath
from typing import Final, Literal, TypeAlias

from graphscene import Call, Dispatch, ExecutionLimits

from devscene_flow_host.host.time_budget import BoundaryRule, EverySet, TimeBudget
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError

STOP_FILE: Final = "STOP"
PAUSE_FILE: Final = "PAUSE"
KILL_SWITCH_FILE: Final = "AUTONOMOUS_STOP"
DISPATCH_COUNTER_FILE: Final = ".dispatch_counter"

MAX_CONCURRENT_DISPATCHES: Final = 5
MAX_ATTEMPTS: Final = 3
BACKOFF_SECONDS: Final = 60.0
BACKOFF_ENV: Final = "PD_BACKOFF_SECS"
JOB_MODE_ENV: Final = "HARNESS_JOB_MODE"
UNDELIVERED_LIMIT: Final = 3

_COUNTER_LINE: Final = re.compile("([0-9]+)\n")
_DECIMAL: Final = re.compile("[0-9]+")


HaltedBy: TypeAlias = Literal["pause", "budget"]


class FileRunSignals:
    def __init__(
        self,
        repo_root: Path,
        state_dir: str,
        *,
        budget: TimeBudget | None = None,
        boundary: BoundaryRule | None = None,
        first_exempt: bool = True,
    ) -> None:
        self._state = repo_root / state_dir
        self._budget = budget
        self._boundary: BoundaryRule = (
            EverySet(MAX_CONCURRENT_DISPATCHES) if boundary is None else boundary
        )
        self._first_exempt = first_exempt
        self._answered_a_stopping_point = False
        self._halted_by: HaltedBy | None = None
        self._time_stop: str | None = None

    @property
    def halted_by(self) -> HaltedBy | None:
        return self._halted_by

    @property
    def time_stop(self) -> str | None:
        return self._time_stop

    def stop_requested(self) -> bool:
        return (self._state / STOP_FILE).exists()

    def pause_requested(self, pending: Sequence[Dispatch | Call]) -> bool:
        seconds = self._boundary.seconds(pending)
        if seconds is None:
            return False
        first = self._first_exempt and not self._answered_a_stopping_point
        self._answered_a_stopping_point = True
        if (self._state / PAUSE_FILE).exists():
            self._halted_by = "pause"
            return True
        if self._budget is not None and not first and not self._budget.fits(seconds):
            self._halted_by = "budget"
            self._time_stop = self._budget.detail(seconds)
            return True
        return False


def kill_switch_present(main_repo: Path) -> bool:
    return (main_repo / read_config(main_repo).state_dir / KILL_SWITCH_FILE).exists()


class KillSwitchSignals:
    def __init__(self, inner: FileRunSignals, main_repo: Path) -> None:
        self._inner = inner
        self._main_repo = main_repo

    @property
    def halted_by(self) -> HaltedBy | None:
        return self._inner.halted_by

    @property
    def time_stop(self) -> str | None:
        return self._inner.time_stop

    def stop_requested(self) -> bool:
        return self._inner.stop_requested() or kill_switch_present(self._main_repo)

    def pause_requested(self, pending: Sequence[Dispatch | Call]) -> bool:
        return self._inner.pause_requested(pending)


class FileDispatchCounter:
    def __init__(self, repo_root: Path, state_dir: str) -> None:
        self._rel = PurePosixPath(state_dir, DISPATCH_COUNTER_FILE).as_posix()
        self._path = repo_root / self._rel

    def reset(self) -> None:
        self._write(0)

    def total(self) -> int:
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError:
            raise RecordError(f"the dispatch counter '{self._rel}' does not exist") from None
        try:
            text = raw.decode("ascii")
        except UnicodeDecodeError:
            text = ""
        line = _COUNTER_LINE.fullmatch(text)
        if line is None:
            raise RecordError(f"{self._rel}: not one decimal line")
        return int(line.group(1), 10)

    def increment(self) -> int:
        total = self.total() + 1
        self._write(total)
        return total

    def _write(self, total: int) -> None:
        descriptor, temporary = tempfile.mkstemp(
            dir=self._path.parent, prefix=f"{DISPATCH_COUNTER_FILE}."
        )
        try:
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(f"{total}\n".encode("ascii"))
            os.replace(temporary, self._path)
        except BaseException:
            with contextlib.suppress(FileNotFoundError):
                os.unlink(temporary)
            raise


def capped_seconds(environ: Mapping[str, str], name: str, cap: float) -> float:
    raw = environ.get(name, "")
    if _DECIMAL.fullmatch(raw) is None:
        return cap
    return min(float(int(raw, 10)), cap)


def backoff_seconds(environ: Mapping[str, str] = os.environ) -> float:
    return capped_seconds(environ, BACKOFF_ENV, BACKOFF_SECONDS)


def in_job(environ: Mapping[str, str] | None = None) -> bool:
    return (os.environ if environ is None else environ).get(JOB_MODE_ENV) == "1"


def planning_limits() -> ExecutionLimits:
    return ExecutionLimits(
        max_attempts=MAX_ATTEMPTS,
        backoff_seconds=backoff_seconds(),
        dispatch_cap=None,
        run_timeout_seconds=None,
        max_concurrent_dispatches=MAX_CONCURRENT_DISPATCHES,
    )

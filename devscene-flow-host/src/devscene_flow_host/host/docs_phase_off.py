"""`DocsPhaseOff`: the work of `settle_docs_phase_off`, the function both docs graphs run when the
docs phase is found off. It asks, then acts on the answer.

The rule:
- An answer is an answered pair on disk raised by exactly `<flow> <SWITCHED_OFF_NODE>` +
  `RAISED_BY_SUFFIX`, read at each call; `raised_at_switched_off` is the one test of that origin. It
  is unused until its index is in `used_answers`, so one answer settles the phase once per drive: an
  agent that reports the phase off again asks again. The indices given as `used_answers` are used
  from the start. An answer answers the docs-phase question only when its question's first line is
  `# ` + `PHASE_OFF_TITLE`; a pair answering another park of the node, a failed call's or a wrong
  commit's, never skips the entry.
- `settle` does the first of these that holds:
  1. The ledger has `entry` skipped: commit it, `SKIPPED_OUTCOME`.
  2. The run copy's configuration cannot be read: `commit_failure`'s result.
  3. `phases.docs` is `True` and there is an unused answer of the node: `PHASE_ON_OUTCOME`. Or it is
     `False` and there is an unused answer to the docs-phase question: mark the entry by
     `host/ledger_skips.py` → `skip_docs_phase` and commit it, `SKIPPED_OUTCOME`.
  4. Otherwise `PHASE_OFF_OUTCOME`, its detail `PHASE_OFF_DETAIL`.
- `used_answers` takes every such pair on disk in 1, in 3 once the phase is on or the entry is
  marked, whether or not the commit then lands, and in 4 when `phases.docs` is `false` or neither
  `true` nor `false`. An error before the mark is written takes none.
- `put_back` runs before the entry is marked and before a commit made again.
- The commit is one pushed `ledger-flip`, mapped as `host/entry_ticks.py` → `tick_entry` maps its
  own: a refusal is `commit_failure`'s result, a commit not as asked `LANDED_WRONG_OUTCOME`, a push
  that did not land `report_push`'s, a held one noted on `latch`.

Deliberately not covered:
- The park's title and body, which pairs were used before the drive, and which the drive reports as
  consumed: the row's.
- Finding the phase off: `host/docs_survey_step.py`'s, `host/docs_next_target.py`'s and the survey
  agent's.
"""

import asyncio
from collections.abc import Awaitable, Callable, Iterable
from pathlib import Path
from typing import Final

from graphscene import Completed, NodeResult

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    commit_artifact,
    commit_wrapper_path,
    landed_wrong_reason,
)
from devscene_flow_host.host.docs_phase_off_park import PHASE_OFF_TITLE
from devscene_flow_host.host.entry_ticks import log_landed, report_push
from devscene_flow_host.host.ledger_skips import skip_docs_phase
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import (
    COMMITTED_OUTCOME,
    commit_failure,
    commit_outcome,
)
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.run_records import RAISED_BY_SUFFIX
from devscene_flow_host.records.clarifications import (
    AnsweredPair,
    read_answered_pairs,
    read_pair_text,
)
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import (
    SKIPPED_VALUE,
    read_ledger_entries,
    read_recorded_run_mode,
)

SWITCHED_OFF_NODE: Final = "switched_off"
PHASE_OFF_OUTCOME: Final = "phase_off"
PHASE_ON_OUTCOME: Final = "phase_on"
SKIPPED_OUTCOME: Final = "skipped"
PHASE_OFF_DETAIL: Final = (
    "{entry}: the run recorded phases.docs as {recorded}; devscene.config.json now has {live}"
)
ENTRY_SKIPPED_LINE: Final = "{phase}: ledger entry {entry} skipped: {sha} {subject}"
_DOCS_PHASE: Final = "docs"
_TRUE: Final = "true"
_FALSE: Final = "false"
_NOT_RECORDED: Final = "absent"
_NEITHER: Final = "a value that is neither true nor false"
_LEDGER_FLIP_ARTIFACT: Final = "ledger-flip"


class DocsPhaseOff:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        flow: str,
        entry: str,
        put_back: Callable[[], Awaitable[None]],
        narrate: Callable[[str], None],
        observations: Observations,
        latch: HeldPushLatch,
        used_answers: Iterable[int] = (),
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._flow = flow
        self._entry = entry
        self._put_back = put_back
        self._narrate = narrate
        self._observations = observations
        self._latch = latch
        self._used = set(used_answers)

    @property
    def used_answers(self) -> tuple[int, ...]:
        return tuple(sorted(self._used))

    async def settle(self) -> NodeResult:
        try:
            return await self._settle()
        except (CommitPointError, RecordError) as error:
            return commit_failure(error)

    async def _settle(self) -> Completed:
        answers, decided = await asyncio.to_thread(self._answers)
        if await asyncio.to_thread(self._entry_skipped):
            self._used |= answers
            await self._put_back()
            return await self._commit()
        config = await asyncio.to_thread(read_config, self._repo_root)
        live = config.phases[_DOCS_PHASE]
        if live is None:
            asked = await self._ask(live)
            self._used |= answers
            return asked
        if live:
            if answers <= self._used:
                return await self._ask(live)
            self._used |= answers
            return Completed(PHASE_ON_OUTCOME)
        if decided <= self._used:
            asked = await self._ask(live)
            self._used |= answers
            return asked
        await self._put_back()
        await asyncio.to_thread(
            skip_docs_phase, self._repo_root, self._state_dir, self._branch, self._entry
        )
        self._used |= answers
        return await self._commit()

    def _answers(self) -> tuple[set[int], set[int]]:
        """Every answered pair of the node, and those that answer the docs-phase question."""
        title = f"# {PHASE_OFF_TITLE.format(node=SWITCHED_OFF_NODE)}"
        answers: set[int] = set()
        decided: set[int] = set()
        for pair in read_answered_pairs(self._repo_root, self._state_dir, self._branch):
            if not raised_at_switched_off(pair, self._flow):
                continue
            answers.add(pair.index)
            first = read_pair_text(self._repo_root, pair.question).split("\n", 1)[0]
            if first.removesuffix("\r") == title:
                decided.add(pair.index)
        return answers, decided

    def _entry_skipped(self) -> bool:
        entries = read_ledger_entries(self._repo_root, self._state_dir, self._branch)
        return any(held.id == self._entry and held.mark == SKIPPED_VALUE for held in entries)

    async def _ask(self, live: bool | None) -> Completed:
        mode = await asyncio.to_thread(
            read_recorded_run_mode, self._repo_root, self._state_dir, self._branch
        )
        detail = PHASE_OFF_DETAIL.format(
            entry=self._entry,
            recorded=_word(mode.phases.get(_DOCS_PHASE), _NOT_RECORDED),
            live=_word(live, _NEITHER),
        )
        return Completed(PHASE_OFF_OUTCOME, detail)

    async def _commit(self) -> Completed:
        result = await commit_artifact(
            commit_wrapper_path(self._main_repo),
            self._repo_root,
            _LEDGER_FLIP_ARTIFACT,
            entry=self._entry,
            push=True,
        )
        outcome = commit_outcome(landed_wrong_reason(result, flip=None))
        if outcome.outcome == COMMITTED_OUTCOME:
            log_landed(ENTRY_SKIPPED_LINE, self._entry, result, self._narrate)
            outcome = Completed(SKIPPED_OUTCOME)
        report_push(self._entry, result, self._narrate, self._observations, self._latch)
        return outcome


def raised_at_switched_off(pair: AnsweredPair, flow: str) -> bool:
    return pair.raised_by == f"{flow} {SWITCHED_OFF_NODE}{RAISED_BY_SUFFIX}"


def _word(value: bool | None, none_word: str) -> str:
    if value is None:
        return none_word
    return _TRUE if value else _FALSE

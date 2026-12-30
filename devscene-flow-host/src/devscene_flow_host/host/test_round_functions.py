"""The function nodes of the interactive tests' graph, a task run's or a user-review round's, as one
GraphScene `FunctionHost`, `TestRoundFunctions`, with `TEST_ROUND_FUNCTIONS`, the table of their
step-mode outcomes, and `cap_answered`.

The rule: each function runs one effect, checks before it acts, and is safe to run again. Whose
tests they are is `scope`'s, a `QaScope`: the round comes from the tree by its `test_round` on every
call, the testers' results from the `RoundResultsStore` of its `review_round`, and its `entry` opens
every narrated line.
- `resolve_test_round` has no effect. It is `passed` with no UI-test plan or no open test. With a
  round's findings still open it is `round_cap` when `ROUND_CAP` or more of the scope's rounds
  failed, no fix of that list has started and `cap_answered` does not hold, else `fix`. Otherwise it
  is `run`.
- `cap_answered` is whether an answered question of `flow`, an archived one included, has the line
  `TEST_ROUND_LINE` naming the list.
- `pick_test` judges by `standing_results`: `uncommitted_pass` for an open test that passed; else
  `next`, the first open test without a result, recorded as `current`; else `done`.
- `start_dev_server` maps `ensure_dev_server`'s answer. `not_started` carries the cause as its
  detail, and `start_log()` is the end of that server's output, for the caller's question. An
  unchecked server is noted. `DevServerStarting` propagates.
- `commit_test_pass` takes the record's first `PASS`, ticked on disk or not, commits it and moves
  the test to the record's `passed`. With no `PASS` left, or one `HEAD` already holds, it makes no
  commit and is `committed`.
- That commit takes the UI-test index whole, so it is refused while the index differs from `HEAD` in
  more than this test's tick.
- `conclude_test_round` stops the dev server first, narrating what may be left, and notes each
  blocked test. With a `FAIL` it writes the merged index and is `failed`. A file there that no
  commit holds is moved away by `set_aside`, unless it already has the text to write. With no `FAIL`
  it is `passed`, but refused while an open test has no result that counts, since the entry would
  be ticked over a test that never ran.
- For a user-review round, `start_dev_server` and `conclude_test_round` also keep what the user is
  told when that round ends, in `RoundTestReportStore`: an unchecked server, and the blocked tests
  of the test round that ended, none included, so an older one's are dropped.
- `commit_test_findings` commits the merged index and the files of the `FAIL` results. Every other
  uncommitted path in the round's folder is in the leave-out list, written beside the results'
  record under `RefusalStore`'s lock. The record is cleared once `HEAD` holds the merged index,
  which a second run finds without a commit.
- Both commits are refused while a file of a result differs from what its tester left and no commit
  holds it.
- `tick_interactive_tests` flips the scope's entry and makes the unpushed `ledger-flip` commit. The
  record is cleared once that tick is committed. For the task run it calls `note_rounds` first.
- `push_branch` is `push_outcome` over the main checkout's push script; a refused push's
  `PushPointError` propagates.
- A refusal is `Failed("agent", …)` for as long as it holds. A `CommitPointError` or a `RecordError`
  is `commit_failure`'s result. Each reason has passed `clean`, the caller's machine-path cleaner,
  since a question may commit it. An unknown function raises `ValueError`.

Deliberately not covered:
- Taking back a tick that no commit holds: the row's, before the walk starts.
- Stopping the dev server on any end of a call but `conclude_test_round`: the row's.
- The questions' texts, the walk and its signals.
- Noting a user-review round's many failed test rounds: that is done when the round ends, because
  its entry may be resolved without this tick.
- An edit of the merged index between its writing and its commit: the commit takes the file.
- An `OSError`: it propagates, as from every commit function.
"""

import asyncio
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import date
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, Failed, NodeResult

from devscene_flow_host.host.commit_points import (
    LEAVE_OUT_SUFFIX,
    CommitPointError,
    commit_artifact,
    commit_review_file,
    commit_test_pass,
    commit_wrapper_path,
    flip_ledger_entry,
    landed_wrong_reason,
    unit_landed_wrong_reason,
    write_leave_out,
)
from devscene_flow_host.host.dev_server import (
    DevServerRequest,
    Halted,
    NotStarted,
    ensure_dev_server,
)
from devscene_flow_host.host.dev_server_record import (
    ProcessReader,
    read_processes,
    stop_dev_server,
)
from devscene_flow_host.host.docs_progress import document_digest
from devscene_flow_host.host.entry_ticks import TICKED_LINE, log_landed
from devscene_flow_host.host.loop_prompts import FAIL_OUTCOME, PASS_OUTCOME
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import (
    COMMITTED_OUTCOME,
    PUSH_BRANCH,
    PUSHED_OUTCOME,
    commit_failure,
    commit_outcome,
    push_outcome,
)
from devscene_flow_host.host.push_points import PushPointError, push_branch, push_script_path
from devscene_flow_host.host.qa_scope import TASK_QA, QaScope
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.round_test_report import RoundTestReportStore
from devscene_flow_host.host.set_aside import set_aside
from devscene_flow_host.host.test_findings import merged_index_text
from devscene_flow_host.host.test_observations import (
    note_blocked,
    note_rounds,
    note_unchecked_server,
)
from devscene_flow_host.host.test_results import (
    BLOCKED_OUTCOME,
    RoundResults,
    RoundResultsStore,
    TestResult,
    standing_results,
    test_results_path,
)
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import UI_TEST_INDEX
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import (
    committed_bytes,
    is_as_committed,
    uncommitted_changes,
)
from devscene_flow_host.records.readiness import read_committed_readiness, read_readiness
from devscene_flow_host.records.round_parks import read_round_pairs
from devscene_flow_host.records.text import encodable_line
from devscene_flow_host.records.ui_test_rounds import (
    TEST_WORD,
    TestRound,
    fixes_started,
    merged_index_path,
    test_index_path,
    test_round_folder,
)

RESOLVE_TEST_ROUND: Final = "resolve_test_round"
PICK_TEST: Final = "pick_test"
START_DEV_SERVER: Final = "start_dev_server"
COMMIT_TEST_PASS: Final = "commit_test_pass"
CONCLUDE_TEST_ROUND: Final = "conclude_test_round"
COMMIT_TEST_FINDINGS: Final = "commit_test_findings"
TICK_INTERACTIVE_TESTS: Final = "tick_interactive_tests"
RUN_OUTCOME: Final = "run"
PASSED_OUTCOME: Final = "passed"
FIX_OUTCOME: Final = "fix"
ROUND_CAP_OUTCOME: Final = "round_cap"
NEXT_OUTCOME: Final = "next"
UNCOMMITTED_PASS_OUTCOME: Final = "uncommitted_pass"
DONE_OUTCOME: Final = "done"
READY_OUTCOME: Final = "ready"
NOT_STARTED_OUTCOME: Final = "not_started"
INTERRUPTED_OUTCOME: Final = "interrupted"
FAILED_OUTCOME: Final = "failed"
TEST_ROUND_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        RESOLVE_TEST_ROUND: RUN_OUTCOME,
        PICK_TEST: NEXT_OUTCOME,
        START_DEV_SERVER: READY_OUTCOME,
        COMMIT_TEST_PASS: COMMITTED_OUTCOME,
        PUSH_BRANCH: PUSHED_OUTCOME,
        CONCLUDE_TEST_ROUND: PASSED_OUTCOME,
        COMMIT_TEST_FINDINGS: COMMITTED_OUTCOME,
        TICK_INTERACTIVE_TESTS: COMMITTED_OUTCOME,
    }
)
ROUND_CAP: Final = 3
# A line of its own in the round cap's question, which `cap_answered` finds.
TEST_ROUND_LINE: Final = "Test round: {index}"

RUN_LINE: Final = "{entry}: round {number} runs the open interactive tests"
NOTHING_OPEN_LINE: Final = "{entry}: no interactive test is left to run"
FIX_LINE: Final = (
    "{entry}: round {number} has open findings; they are fixed one by one, then the open tests run "
    "again"
)
ROUND_CAP_LINE: Final = "{entry}: {failed} rounds failed; the run asks before the next fixes"
PASS_LINE: Final = "{entry}: UI test {test} marked passing: {sha} {subject}"
FINDINGS_LINE: Final = "{entry}: round {number}'s findings committed: {sha} {subject}"
SERVER_LEFT_LINE: Final = "{entry}: {line}"
MOVED_LINE: Final = "{entry}: {index} was in the way and no commit holds it; it is kept in {folder}"

INDEX_CHANGED_CAUSE: Final = (
    "the commit of UI test {test}'s pass takes {index} whole, and that file holds a change besides "
    "the test's tick that no commit holds. Commit or take back that change, then answer."
)
FILES_CHANGED_CAUSE: Final = (
    "these files are not as their tester left them, and no commit holds them: {paths}. Commit them "
    "or put them back, then answer."
)
NO_RESULT_CAUSE: Final = (
    "these UI tests are open and have no result that counts: {tests}. A file their tester wrote "
    "was changed, or they are new. Put the file back, or take the new test out, then answer."
)
NO_FAILURES_CAUSE: Final = "no failed test of round {number} is recorded, so there is no list"

_REFUSED: Final = "{function} at '{node}': {cause}"
_LEDGER_FLIP_ARTIFACT: Final = "ledger-flip"
_NOT_REPORTED: Final = "not reported"


def cap_answered(repo_root: Path, state_dir: str, branch: str, flow: str, index: str) -> bool:
    """`flow` is the one the question was raised in, and `index` the repo-relative merged index of
    the round that failed."""
    line = TEST_ROUND_LINE.format(index=index)
    return bool(read_round_pairs(repo_root, state_dir, branch, flow, line))


class _RefusedError(Exception):
    """A step that may not go on; the message is the cause."""


class TestRoundFunctions:
    """`halted` and `call_ends` are `ensure_dev_server`'s, and `environ` is the environment of the
    server and of its scripts."""

    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        plugin_dir: Path,
        environ: Mapping[str, str],
        halted: Callable[[], bool],
        call_ends: Callable[[], bool],
        observations: Observations,
        clean: Callable[[str], str],
        narrate: Callable[[str], None],
        today: Callable[[], date] = date.today,
        read_processes: ProcessReader = read_processes,
        scope: QaScope = TASK_QA,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._server = DevServerRequest(repo_root, state_dir, branch, plugin_dir, environ)
        self._halted = halted
        self._call_ends = call_ends
        self._observations = observations
        self._clean = clean
        self._narrate = narrate
        self._today = today
        self._read_processes = read_processes
        self._scope = scope
        self._store = RoundResultsStore(repo_root, state_dir, branch, scope.review_round)
        self._report = (
            None
            if scope.review_round is None
            else RoundTestReportStore(repo_root, state_dir, branch, scope.review_round)
        )
        self._plan = UI_TEST_INDEX.format(state_dir=state_dir, branch=branch)
        self._start_log = ""

    def start_log(self) -> str:
        return self._start_log

    def provides(self, function: str) -> bool:
        return function in TEST_ROUND_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function not in TEST_ROUND_FUNCTIONS:
            raise ValueError(f"TestRoundFunctions provides no function '{call.function}'")
        try:
            return await self._run(call.function)
        except PushPointError:
            raise
        except _RefusedError as error:
            cause = _REFUSED.format(function=call.function, node=call.node, cause=error)
            return Failed("agent", self._clean(cause))
        except (CommitPointError, RecordError) as error:
            failure = commit_failure(error)
            return Failed(failure.failure, self._clean(failure.reason))

    async def _run(self, function: str) -> NodeResult:
        if function == RESOLVE_TEST_ROUND:
            return await asyncio.to_thread(self._resolve)
        if function == PICK_TEST:
            return await asyncio.to_thread(self._pick)
        if function == START_DEV_SERVER:
            return await self._start()
        if function == COMMIT_TEST_PASS:
            return await self._commit_pass()
        if function == CONCLUDE_TEST_ROUND:
            return await self._conclude()
        if function == COMMIT_TEST_FINDINGS:
            return await self._commit_findings()
        if function == TICK_INTERACTIVE_TESTS:
            return await self._tick()
        pushed = await push_branch(push_script_path(self._main_repo), self._repo_root)
        return push_outcome(pushed, self._observations)

    def _round(self) -> TestRound:
        return self._scope.test_round(self._repo_root, self._state_dir, self._branch)

    def _say(self, template: str, **values: object) -> None:
        self._narrate(template.format(entry=self._scope.entry, **values).rstrip())

    # --- what comes next --------------------------------------------------------------------------

    def _resolve(self) -> Completed:
        test_round = self._round()
        if not test_round.open_tests:
            self._say(NOTHING_OPEN_LINE)
            return Completed(PASSED_OUTCOME)
        fixing = test_round.fixing
        if fixing is None:
            self._say(RUN_LINE, number=test_round.number)
            return Completed(RUN_OUTCOME)
        place = (self._repo_root, self._state_dir, self._branch)
        if (
            test_round.failed >= ROUND_CAP
            and not fixes_started(self._repo_root, fixing)
            and not cap_answered(*place, self._scope.flow, fixing)
        ):
            self._say(ROUND_CAP_LINE, failed=test_round.failed)
            return Completed(ROUND_CAP_OUTCOME)
        self._say(FIX_LINE, number=test_round.number)
        return Completed(FIX_OUTCOME)

    def _pick(self) -> Completed:
        test_round = self._round()
        held = standing_results(self._repo_root, self._store.read(), test_round)
        if PASS_OUTCOME in (result.outcome for result in held.results.values()):
            return Completed(UNCOMMITTED_PASS_OUTCOME)
        due = next((test for test in test_round.open_tests if test not in held.results), None)
        if due is None:
            return Completed(DONE_OUTCOME)
        self._store.write(replace(held, current=due))
        return Completed(NEXT_OUTCOME)

    async def _start(self) -> Completed:
        answer = await ensure_dev_server(
            self._server,
            halted=self._halted,
            call_ends=self._call_ends,
            read_processes=self._read_processes,
        )
        if isinstance(answer, Halted):
            return Completed(INTERRUPTED_OUTCOME)
        if isinstance(answer, NotStarted):
            self._start_log = answer.log
            return Completed(NOT_STARTED_OUTCOME, self._clean(encodable_line(answer.cause)))
        if not answer.checked:
            await asyncio.to_thread(self._note_unchecked)
        return Completed(READY_OUTCOME)

    def _note_unchecked(self) -> None:
        note_unchecked_server(
            self._observations,
            self._repo_root,
            self._state_dir,
            self._branch,
            review_round=self._scope.review_round,
        )
        if self._report is not None:
            self._report.set_unchecked_server()

    # --- a passed test ----------------------------------------------------------------------------

    async def _commit_pass(self) -> Completed:
        held = await asyncio.to_thread(self._store.read)
        test = None if held is None else _first(held, PASS_OUTCOME)
        if held is None or test is None:
            return Completed(COMMITTED_OUTCOME)
        findings_file = test_index_path(self._state_dir, self._branch, held.round, test)
        if not await asyncio.to_thread(self._pass_landed, held.results[test], test, findings_file):
            await asyncio.to_thread(self._check_pass, held.results[test], test)
            result = await commit_test_pass(
                commit_wrapper_path(self._main_repo),
                self._repo_root,
                plan=self._plan,
                test=test,
                findings_file=findings_file,
            )
            wrong = landed_wrong_reason(result, flip=None) or unit_landed_wrong_reason(
                result, word=TEST_WORD, unit_id=str(test)
            )
            if wrong is not None:
                return commit_outcome(wrong)
            sha, subject = result.commit_sha or _NOT_REPORTED, result.subject or ""
            self._say(PASS_LINE, test=test, sha=sha, subject=subject)
        results = {other: result for other, result in held.results.items() if other != test}
        passed = held.passed if test in held.passed else (*held.passed, test)
        await asyncio.to_thread(self._store.write, replace(held, results=results, passed=passed))
        return Completed(COMMITTED_OUTCOME)

    def _pass_landed(self, result: TestResult, test: int, findings_file: str) -> bool:
        """The tick alone does not show it: a pass opened again by hand is ticked in `HEAD` too."""
        if test in self._round().open_tests:
            return False
        committed = read_committed_readiness(self._repo_root, self._plan)
        if not any(
            entry.word == TEST_WORD and entry.id == str(test) and not entry.open
            for entry in committed
        ):
            return False
        return not self._changed([result]) and is_as_committed(self._repo_root, findings_file)

    def _check_pass(self, result: TestResult, test: int) -> None:
        if not self._only_tick_differs(test):
            raise _RefusedError(INDEX_CHANGED_CAUSE.format(test=test, index=self._plan))
        self._check_files([result])

    def _only_tick_differs(self, test: int) -> bool:
        """Whether the UI-test index is as `HEAD` holds it, but for the mark of `test`."""
        held = committed_bytes(self._repo_root, self._plan)
        if held is None:
            return False
        if is_as_committed(self._repo_root, self._plan):
            return True
        path = self._repo_root / self._plan
        before, after = held.split(b"\n"), path.read_bytes().split(b"\n")
        if len(before) != len(after):
            return False
        changed = [(old, new) for old, new in zip(before, after, strict=True) if old != new]
        if len(changed) != 1 or _unticked(changed[0][0]) != _unticked(changed[0][1]):
            return False
        at_head = read_committed_readiness(self._repo_root, self._plan)
        # A changed line that is no entry of the section changes no mark.
        marked = [
            (new.word, new.id)
            for old, new in zip(at_head, read_readiness(path), strict=True)
            if old.open != new.open
        ]
        return marked == [(TEST_WORD, str(test))]

    def _changed(self, results: Sequence[TestResult]) -> list[str]:
        return [
            rel
            for result in results
            for rel, digest in result.files.items()
            if document_digest(self._repo_root / rel) != digest
        ]

    def _check_files(self, results: Sequence[TestResult]) -> None:
        changed = [
            rel
            for rel in self._changed(results)
            if not (self._repo_root / rel).is_file() or not is_as_committed(self._repo_root, rel)
        ]
        if changed:
            raise _RefusedError(FILES_CHANGED_CAUSE.format(paths=", ".join(changed)))

    # --- the end of a round -----------------------------------------------------------------------

    async def _conclude(self) -> Completed:
        left = await stop_dev_server(
            self._repo_root, self._state_dir, self._branch, read_processes=self._read_processes
        )
        if left is not None:
            self._say(SERVER_LEFT_LINE, line=self._clean(left))
        return await asyncio.to_thread(self._judge)

    def _judge(self) -> Completed:
        test_round = self._round()
        held = standing_results(self._repo_root, self._store.read(), test_round)
        blocked = {
            test: result.cause or ""
            for test, result in held.results.items()
            if result.outcome == BLOCKED_OUTCOME
        }
        for test, cause in blocked.items():
            note_blocked(
                self._observations,
                self._repo_root,
                self._state_dir,
                self._branch,
                test=test,
                cause=cause,
                review_round=self._scope.review_round,
            )
        failed = _first(held, FAIL_OUTCOME) is not None
        if failed:
            self._write_merged_index(held)
        else:
            unresolved = [str(test) for test in test_round.open_tests if test not in blocked]
            if unresolved:
                raise _RefusedError(NO_RESULT_CAUSE.format(tests=", ".join(unresolved)))
        if self._report is not None:
            self._report.set_blocked({test: self._clean(cause) for test, cause in blocked.items()})
        return Completed(FAILED_OUTCOME if failed else PASSED_OUTCOME)

    def _write_merged_index(self, held: RoundResults) -> None:
        root, state_dir, branch = self._repo_root, self._state_dir, self._branch
        index = merged_index_path(state_dir, branch, held.round)
        if committed_bytes(root, index) is not None:
            return
        text = merged_index_text(
            root, state_dir, branch, held, today=self._today(), clean=self._clean
        )
        path, data = root / index, text.encode("utf-8")
        if path.is_file() and not path.is_symlink() and path.read_bytes() == data:
            return
        try:
            folder = set_aside(root, state_dir, branch, [index])
        except ValueError as error:
            raise _RefusedError(str(error)) from None
        if folder is not None:
            self._say(MOVED_LINE, index=index, folder=folder)
        replace_file(path, data)

    async def _commit_findings(self) -> Completed:
        test_round = await asyncio.to_thread(self._round)
        index = merged_index_path(self._state_dir, self._branch, test_round.number)
        if await asyncio.to_thread(committed_bytes, self._repo_root, index) is None:
            result = await commit_review_file(
                commit_wrapper_path(self._main_repo),
                self._repo_root,
                plan=index,
                flip=None,
                leave_out=await asyncio.to_thread(self._leave_out, test_round.number, index),
            )
            wrong = landed_wrong_reason(result, flip=None)
            if wrong is not None:
                return commit_outcome(wrong)
            sha, subject = result.commit_sha or _NOT_REPORTED, result.subject or ""
            self._say(FINDINGS_LINE, number=test_round.number, sha=sha, subject=subject)
        await asyncio.to_thread(self._store.clear)
        return Completed(COMMITTED_OUTCOME)

    def _leave_out(self, number: int, index: str) -> str | None:
        """The repo-relative leave-out list, `None` when nothing is to be left out."""
        held = self._store.read()
        failures = (
            []
            if held is None or held.round != number
            else [result for result in held.results.values() if result.outcome == FAIL_OUTCOME]
        )
        if not failures:
            raise _RefusedError(NO_FAILURES_CAUSE.format(number=number))
        self._check_files(failures)
        taken = {index, *(rel for result in failures for rel in result.files)}
        folder = f"{test_round_folder(self._state_dir, self._branch, number)}/"
        left = [
            rel
            for rel in uncommitted_changes(self._repo_root)
            if rel.startswith(folder) and rel not in taken
        ]
        if not left:
            return None
        record = test_results_path(
            self._repo_root, self._state_dir, self._branch, self._scope.review_round
        )
        path = record.with_name(record.name.removesuffix(".json") + LEAVE_OUT_SUFFIX)
        with RefusalStore(self._repo_root, self._state_dir, self._branch).lock():
            return write_leave_out(self._repo_root, path, left)

    # --- the ledger -------------------------------------------------------------------------------

    async def _tick(self) -> Completed:
        entry = self._scope.entry
        if self._scope.review_round is None:
            test_round = await asyncio.to_thread(self._round)
            note_rounds(self._observations, test_round.failed)
        await asyncio.to_thread(
            flip_ledger_entry, self._repo_root, self._state_dir, self._branch, entry
        )
        result = await commit_artifact(
            commit_wrapper_path(self._main_repo),
            self._repo_root,
            _LEDGER_FLIP_ARTIFACT,
            entry=entry,
            push=False,
        )
        outcome = commit_outcome(landed_wrong_reason(result, flip=None))
        if outcome.outcome == COMMITTED_OUTCOME:
            if result.committed:
                log_landed(TICKED_LINE, entry, result, self._narrate, phase=entry)
            # A blocked result has no file to go stale, so it would count again if the entry is
            # reopened.
            await asyncio.to_thread(self._store.clear)
        return outcome


def _first(held: RoundResults, outcome: str) -> int | None:
    return next((test for test, result in held.results.items() if result.outcome == outcome), None)


def _unticked(line: bytes) -> bytes:
    return line.replace(b"[x]", b"[ ]", 1)

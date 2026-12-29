"""The two side effects every planning hook is built from: one artifact commit through the main
checkout's commit wrapper, and one ledger-entry flip.

The rule:
- `commit_wrapper_path` is the one place the main checkout's commit wrapper is resolved:
  `<main_repo>/<scriptsDir>/commit-on-branch.sh`, `scriptsDir` read through `read_config`.
- `commit_artifact` is `prl_artifact_commit` (`cli/templates/scripts/lib/planning-record-lib.sh`).
  The caller names the kind and the ledger entry `--flip` ticks in the same commit; the kind's
  subject and paths are `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`'s. The
  call is `bash <wrapper> --repo <worktree>
  --artifact <kind> [--round <n>] [--iteration <k>] [--entry <id>] [--flip <id>] [--path <p>]…
  [--push [--hold-workflows]]`, one `--path` per `paths` item in order, `--push` only when `push` is
  true, one fixed
  argument vector with no shell, its working directory the worktree, stdout and stderr both
  captured. Exit `0` and
  exit `3` return a `CommitResult` read from the wrapper's return block (`commit-on-branch.sh` →
  **THE RETURN**): each `_RETURN_KEYS` line by its prefix, in any order, the first occurrence
  deciding; `committed` is `True` on exit `0`; `pushed` is `yes`, `no`, `failed`, `refused`, `held`
  or `gone`, and on exit `3` `held` or `None`. Exit `4` (a ref lock, no commit made) is a
  `CommitRefLockError`; exit `5` (`--require-work` found no work file, nothing ticked or committed)
  a `CommitNoWorkError`; any other exit a `CommitPointError`. Each names the kind, the exit and the
  last stdout `error: ` line's cause, or `no message`. On `asyncio.CancelledError` the child is
  killed and awaited, and the cancellation re-raised.
- `commit_artifact` adds `--hold-workflows` to a call with `--push` only outside a GitHub job
  (`in_job`) and only when `unpushed_workflow_paths` is not empty before the commit. A `RecordError`
  or `OSError` of that read adds nothing, so the push script still refuses such a push.
- This module is the one home of the ref-lock retry for a caller with no GraphScene attempt rules
  behind it, through `commit_artifact_retrying` for a ref lock alone and `commit_artifact_twice` for
  any refusal.
- `commit_artifact_retrying` calls `commit_artifact`, retries a `CommitRefLockError` alone up to
  `MAX_ATTEMPTS` attempts with `backoff_seconds()` between them, and raises the last one. Any other
  error propagates at once.
- `commit_artifact_twice` makes at most two calls. A refusal is any `Exception` of `commit_artifact`
  or a `landed_wrong_reason`. After each one it awaits `landed()`, the caller's check of whether the
  commit is at `HEAD` after all: true is `None`, with no further call. After a first refusal that
  did not land it makes the same call again, after `backoff_seconds()` for a `CommitRefLockError`;
  after a second it raises a `CommitPointError` with that refusal's one-line cause.
- `commit_unit` is `plugin/instructions/unit_loop_core.md` → `## The unit loop` step 5's call less
  its push: `bash <wrapper> --repo <worktree> --unit <unit> --plan <plan> --id <unit_id>
  [--findings <findings>] [--prefix <prefix>] [--leave-out <leave_out>] [--require-work]`,
  `--prefix` only when `prefix` is given, `--leave-out` only when `leave_out` is,
  `--require-work` only when `require_work` is true, never `--push`,
  `unit` `task` or `review_item`, or a `ValueError` before any child runs. It shares
  `commit_artifact`'s child, return-block read and exit mapping, the messages naming
  `--unit <unit>` in place of `--artifact <kind>`. `staged` and `index_sync` are read from the
  return block like every other key, `None` when absent.
- `landed_wrong_reason` is `None` for an exit-`3` result and for a commit that landed as asked;
  otherwise one line opening `commit_sha: <sha or "not reported">`, then the first cause found:
  `files_committed` `0` or not reported; with `flip`, a `ledger_flipped:` value that is neither
  `- [x] <flip>.…` nor `already-[x]: …`; a missing `commit_sha:`.
- `unit_landed_wrong_reason` is `None` for an exit-`3` result; otherwise one line opening
  `commit_sha: <sha or "not reported">`, then the first cause found: a missing `commit_sha:`; a
  `plan_flipped:` value that neither contains `[x] **<word> <unit_id>** — ` nor opens
  `already-[x]: `.
- `commit_review_file` is the review index's commit, carrying the generating entry's tick when
  `flip` is given: `bash <wrapper> --repo <worktree> --unit review_plan_file --plan <plan>
  [--leave-out <leave_out>] [--extra <extra>] [--flip <flip>]`, `--leave-out` only when
  `leave_out` is given, `--extra` only when `extra` is, `--flip` only when `flip` is not `None`,
  never `--push` or `--id`. It shares `commit_artifact`'s child, return-block read and exit
  mapping, the messages naming `--unit review_plan_file`.
- `commit_test_pass` commits a passed interactive test, its tick in the UI-test index and its
  findings file: `bash <wrapper> --repo <worktree> --unit ui_test_pass --plan <plan> --id <test>
  --extra <findings_file>`, never `--push`. It shares `commit_artifact`'s child, return-block read
  and exit mapping, the messages naming `--unit ui_test_pass`.
- `leave_out`, of `commit_unit` and `commit_review_file` alike, is the repo-relative path, under
  the state directory, of a NUL-separated list of repo-relative paths the commit leaves out.
- `write_leave_out` is the one writer of that list. It writes `rels` to `path` whole, each path
  NUL-terminated, and returns `path` repo-relative. It takes no lock: the caller holds
  `RefusalStore`'s. The file's name ends in `LEAVE_OUT_SUFFIX`; which paths are on the list is the
  caller's.
- `flip_ledger_entry` is `prl_ledger_flip`'s file half, for the flip-alone form only — a flip
  riding on an artifact commit is the wrapper's, through `--flip`. It flips a planning entry, a
  loop row's ledger entry (`IMPLEMENTATION_ENTRY`), a review entry (`PARITY_REVIEW_ENTRIES`,
  `ARCHITECTURE_REVIEW_ENTRIES`, `BRANCH_REVIEW_ENTRIES`, `SKEPTIC_REVIEW_ENTRIES`), the
  code-review fix entry (`CODE_REVIEW_ENTRY`), the interactive tests' entry `E` (`QA_ENTRY`), the
  Run gates entry (`RUN_GATES_ENTRY`), the docs entry `Dd` (`DOCS_ENTRY`), the
  branch-statistics entry `Ds` (`STATISTICS_ENTRY`), the improvement-observations entry `Do`
  (`OBSERVATIONS_ENTRY`), the clarification-digest
  entry `Dc` (`CLARIFICATION_DIGEST_ENTRY`), the run-complete entry `D` (`RUN_COMPLETE_ENTRY`),
  the user-review engine's fix-implementation entry `R3` (`FIX_IMPLEMENTATION_ENTRY`), its
  UI-test plan entry `RU` (`UI_TEST_PLAN_ENTRY`), its interactive tests' entry `R4`
  (`REVIEW_QA_ENTRY`), its Run gates entry `RG`
  (`USER_REVIEW_RUN_GATES_ENTRY`), the round's docs entry `R5d` (`REVIEW_DOCS_ENTRY`), the
  round's statistics entry `R5s` (`REVIEW_STATISTICS_ENTRY`), the round's
  improvement-observations entry `R5o` (`REVIEW_OBSERVATIONS_ENTRY`), the round's
  clarification-digest entry `R5c` (`REVIEW_DIGEST_ENTRY`) or the round-complete entry `R5`
  (`ROUND_COMPLETE_ENTRY`), any other a `ValueError`. The first line
  opening an entry's mark decides; `- [ ] <id>.` becomes `- [x] <id>.` with the rest of the line
  kept and returns `True`; `[x]` or `[-]` leaves the file untouched and returns `False`. The file
  is replaced atomically, through a temporary file in its own directory and `os.replace`, with mode
  `0o644`. It writes the file only; the `ledger-flip` commit is the caller's next `commit_artifact`
  call.

Deliberately not covered:
- Which checkout's wrapper is called: the caller passes `commit_wrapper_path`'s result for the
  main checkout.
- Which artifact a step owes, and which outcome a `CommitResult` routes to:
  `host/planning_functions.py`'s and `host/entry_loop.py` → `flip_row_entry`'s and
  `commit_review`'s; for a unit
  commit, and the push after it, `commit_entry`'s.
- The wrapper's own subjects and path sets (`unit-commit-lib.sh` → `ucl_artifact`), its re-sync
  of a commit that landed with exit 1, and its push; a push the caller runs apart from the commit
  is `host/push_points.py`'s.
"""

import asyncio
import contextlib
import os
import tempfile
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.host.run_control import MAX_ATTEMPTS, backoff_seconds, in_job
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import unpushed_workflow_paths
from devscene_flow_host.records.ledger import (
    ARCHITECTURE_REVIEW_ENTRIES,
    BRANCH_REVIEW_ENTRIES,
    CLARIFICATION_DIGEST_ENTRY,
    CODE_REVIEW_ENTRY,
    DOCS_ENTRY,
    DONE_MARK,
    FIX_IMPLEMENTATION_ENTRY,
    IMPLEMENTATION_ENTRY,
    OBSERVATIONS_ENTRY,
    OPEN_MARK,
    PARITY_REVIEW_ENTRIES,
    PLANNING_ENTRIES,
    QA_ENTRY,
    REVIEW_DIGEST_ENTRY,
    REVIEW_DOCS_ENTRY,
    REVIEW_OBSERVATIONS_ENTRY,
    REVIEW_QA_ENTRY,
    REVIEW_STATISTICS_ENTRY,
    ROUND_COMPLETE_ENTRY,
    RUN_COMPLETE_ENTRY,
    RUN_GATES_ENTRY,
    SKEPTIC_REVIEW_ENTRIES,
    SKIPPED_MARK,
    STATISTICS_ENTRY,
    UI_TEST_PLAN_ENTRY,
    USER_REVIEW_RUN_GATES_ENTRY,
    ledger_path,
)
from devscene_flow_host.records.text import one_line

COMMIT_WRAPPER: Final = "commit-on-branch.sh"
# `push-branch.sh` takes the same flag.
HOLD_FLAG: Final = "--hold-workflows"
LEAVE_OUT_SUFFIX: Final = ".leave-out"
COMMITTED_EXIT: Final = 0
NOTHING_TO_COMMIT_EXIT: Final = 3
REF_LOCK_EXIT: Final = 4
NO_WORK_EXIT: Final = 5
COMMIT_SHA_KEY: Final = "commit_sha"
SUBJECT_KEY: Final = "subject"
FILES_COMMITTED_KEY: Final = "files_committed"
PLAN_FLIPPED_KEY: Final = "plan_flipped"
LEDGER_FLIPPED_KEY: Final = "ledger_flipped"
PUSHED_KEY: Final = "pushed"
STAGED_KEY: Final = "staged"
INDEX_SYNC_KEY: Final = "index_sync"
_RETURN_KEYS: Final = (
    COMMIT_SHA_KEY,
    SUBJECT_KEY,
    FILES_COMMITTED_KEY,
    PLAN_FLIPPED_KEY,
    LEDGER_FLIPPED_KEY,
    PUSHED_KEY,
    STAGED_KEY,
    INDEX_SYNC_KEY,
)
UNIT_KINDS: Final = ("task", "review_item")
ALREADY_FLIPPED_PREFIX: Final = "already-[x]: "
_NOT_REPORTED: Final = "not reported"
_ERROR_PREFIX: Final = "error: "
_NO_MESSAGE: Final = "no message"
_LEDGER_MODE: Final = 0o644
_FLIPPABLE_ENTRIES: Final = (
    *PLANNING_ENTRIES,
    IMPLEMENTATION_ENTRY,
    *PARITY_REVIEW_ENTRIES,
    *ARCHITECTURE_REVIEW_ENTRIES,
    *BRANCH_REVIEW_ENTRIES,
    *SKEPTIC_REVIEW_ENTRIES,
    CODE_REVIEW_ENTRY,
    QA_ENTRY,
    RUN_GATES_ENTRY,
    DOCS_ENTRY,
    STATISTICS_ENTRY,
    OBSERVATIONS_ENTRY,
    CLARIFICATION_DIGEST_ENTRY,
    RUN_COMPLETE_ENTRY,
    FIX_IMPLEMENTATION_ENTRY,
    UI_TEST_PLAN_ENTRY,
    REVIEW_QA_ENTRY,
    USER_REVIEW_RUN_GATES_ENTRY,
    REVIEW_DOCS_ENTRY,
    REVIEW_STATISTICS_ENTRY,
    REVIEW_OBSERVATIONS_ENTRY,
    REVIEW_DIGEST_ENTRY,
    ROUND_COMPLETE_ENTRY,
)
REVIEW_PLAN_FILE_UNIT: Final = "review_plan_file"
TEST_PASS_UNIT: Final = "ui_test_pass"


class CommitPointError(Exception):
    """A commit point's call failed; the message is one line naming the call and its cause."""


class CommitRefLockError(CommitPointError):
    """The wrapper exited `4`: a ref lock was held and no commit was made."""


class CommitNoWorkError(CommitPointError):
    """The wrapper exited `5`: `--require-work` found no work file; nothing was ticked or
    committed."""


@dataclass(frozen=True)
class CommitResult:
    committed: bool
    commit_sha: str | None
    subject: str | None
    files_committed: int | None
    plan_flipped: str | None
    ledger_flipped: str | None
    pushed: str | None
    staged: str | None
    index_sync: str | None


def commit_wrapper_path(main_repo: Path) -> Path:
    return main_repo / read_config(main_repo).scripts_dir / COMMIT_WRAPPER


async def commit_artifact(
    wrapper: Path,
    worktree: Path,
    kind: str,
    *,
    round_number: int | None = None,
    iteration: int | None = None,
    entry: str | None = None,
    flip: str | None = None,
    paths: Sequence[str] = (),
    push: bool = True,
) -> CommitResult:
    hold = push and not in_job() and await asyncio.to_thread(_workflow_unpushed, worktree)
    argv = [
        "bash",
        str(wrapper),
        "--repo",
        str(worktree),
        "--artifact",
        kind,
        *(["--round", str(round_number)] if round_number is not None else []),
        *(["--iteration", str(iteration)] if iteration is not None else []),
        *(["--entry", entry] if entry is not None else []),
        *(["--flip", flip] if flip is not None else []),
        *(argument for path in paths for argument in ("--path", path)),
        *(["--push"] if push else []),
        *([HOLD_FLAG] if hold else []),
    ]
    return await _run_wrapper(argv, worktree, f"--artifact {kind}")


def _workflow_unpushed(worktree: Path) -> bool:
    try:
        return bool(unpushed_workflow_paths(worktree))
    except (RecordError, OSError):
        return False


async def commit_artifact_retrying(
    wrapper: Path, worktree: Path, kind: str, *, flip: str | None = None, push: bool = True
) -> CommitResult:
    attempt = 1
    while True:
        try:
            return await commit_artifact(wrapper, worktree, kind, flip=flip, push=push)
        except CommitRefLockError:
            if attempt >= MAX_ATTEMPTS:
                raise
            attempt += 1
            await asyncio.sleep(backoff_seconds())


async def commit_artifact_twice(
    wrapper: Path,
    worktree: Path,
    kind: str,
    *,
    landed: Callable[[], Awaitable[bool]],
    paths: Sequence[str] = (),
    push: bool = True,
) -> CommitResult | None:
    """`None` is a commit that landed although the wrapper reported an error."""
    retried = False
    while True:
        refusal: Exception
        try:
            result = await commit_artifact(wrapper, worktree, kind, paths=paths, push=push)
        except Exception as error:
            refusal = error
        else:
            wrong = landed_wrong_reason(result, flip=None)
            if wrong is None:
                return result
            refusal = CommitPointError(wrong)
        if await landed():
            return None
        if retried:
            raise CommitPointError(one_line(str(refusal)) or type(refusal).__name__) from refusal
        retried = True
        if isinstance(refusal, CommitRefLockError):
            await asyncio.sleep(backoff_seconds())


def write_leave_out(repo_root: Path, path: Path, rels: Sequence[str]) -> str:
    replace_file(path, b"".join(os.fsencode(rel) + b"\0" for rel in rels))
    return path.relative_to(repo_root).as_posix()


async def commit_unit(
    wrapper: Path,
    worktree: Path,
    unit: str,
    *,
    plan: str,
    unit_id: str,
    findings: str | None = None,
    prefix: str | None = None,
    require_work: bool = False,
    leave_out: str | None = None,
) -> CommitResult:
    """A path on the `leave_out` list does not count as work for `require_work` either."""
    if unit not in UNIT_KINDS:
        raise ValueError(f"commit_unit takes task or review_item, not '{unit}'")
    argv = [
        "bash",
        str(wrapper),
        "--repo",
        str(worktree),
        "--unit",
        unit,
        "--plan",
        plan,
        "--id",
        unit_id,
        *(["--findings", findings] if findings is not None else []),
        *(["--prefix", prefix] if prefix is not None else []),
        *(["--leave-out", leave_out] if leave_out is not None else []),
        *(["--require-work"] if require_work else []),
    ]
    return await _run_wrapper(argv, worktree, f"--unit {unit}")


async def commit_review_file(
    wrapper: Path,
    worktree: Path,
    *,
    plan: str,
    flip: str | None,
    extra: str | None = None,
    leave_out: str | None = None,
) -> CommitResult:
    argv = [
        "bash",
        str(wrapper),
        "--repo",
        str(worktree),
        "--unit",
        REVIEW_PLAN_FILE_UNIT,
        "--plan",
        plan,
        *(["--leave-out", leave_out] if leave_out is not None else []),
        *(["--extra", extra] if extra is not None else []),
        *(["--flip", flip] if flip is not None else []),
    ]
    return await _run_wrapper(argv, worktree, f"--unit {REVIEW_PLAN_FILE_UNIT}")


async def commit_test_pass(
    wrapper: Path, worktree: Path, *, plan: str, test: int, findings_file: str
) -> CommitResult:
    argv = [
        "bash",
        str(wrapper),
        "--repo",
        str(worktree),
        "--unit",
        TEST_PASS_UNIT,
        "--plan",
        plan,
        "--id",
        str(test),
        "--extra",
        findings_file,
    ]
    return await _run_wrapper(argv, worktree, f"--unit {TEST_PASS_UNIT}")


async def _run_wrapper(argv: Sequence[str], worktree: Path, form: str) -> CommitResult:
    process = await asyncio.create_subprocess_exec(
        *argv,
        cwd=worktree,
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout, _ = await process.communicate()
    except asyncio.CancelledError:
        with contextlib.suppress(ProcessLookupError):
            process.kill()
        await process.wait()
        raise
    rc = process.returncode
    text = stdout.decode("utf-8", errors="replace")
    if rc in (COMMITTED_EXIT, NOTHING_TO_COMMIT_EXIT):
        return _read_return(text, committed=rc == COMMITTED_EXIT)
    message = f"{COMMIT_WRAPPER} {form} exited {rc}: {_last_error(text)}"
    if rc == REF_LOCK_EXIT:
        raise CommitRefLockError(message)
    if rc == NO_WORK_EXIT:
        raise CommitNoWorkError(message)
    raise CommitPointError(message)


def _read_return(stdout: str, *, committed: bool) -> CommitResult:
    values: dict[str, str] = {}
    for line in stdout.splitlines():
        for key in _RETURN_KEYS:
            prefix = f"{key}: "
            if key not in values and line.startswith(prefix):
                values[key] = line[len(prefix) :]
    files = values.get(FILES_COMMITTED_KEY)
    return CommitResult(
        committed=committed,
        commit_sha=values.get(COMMIT_SHA_KEY),
        subject=values.get(SUBJECT_KEY),
        files_committed=int(files) if files is not None and files.isdigit() else None,
        plan_flipped=values.get(PLAN_FLIPPED_KEY),
        ledger_flipped=values.get(LEDGER_FLIPPED_KEY),
        pushed=values.get(PUSHED_KEY),
        staged=values.get(STAGED_KEY),
        index_sync=values.get(INDEX_SYNC_KEY),
    )


def landed_wrong_reason(result: CommitResult, *, flip: str | None) -> str | None:
    if not result.committed:
        return None
    opening = f"{COMMIT_SHA_KEY}: {result.commit_sha or _NOT_REPORTED}"
    if result.files_committed is None:
        return f"{opening} — {FILES_COMMITTED_KEY}: {_NOT_REPORTED}"
    if result.files_committed == 0:
        return f"{opening} — {FILES_COMMITTED_KEY}: 0"
    if flip is not None:
        flipped = result.ledger_flipped
        if flipped is None or not (
            flipped.startswith(DONE_MARK + f"{flip}.") or flipped.startswith(ALREADY_FLIPPED_PREFIX)
        ):
            return f"{opening} — {LEDGER_FLIPPED_KEY}: {flipped or _NOT_REPORTED}, not {flip}"
    if result.commit_sha is None:
        return f"{opening} — no {COMMIT_SHA_KEY}: line"
    return None


def unit_landed_wrong_reason(result: CommitResult, *, word: str, unit_id: str) -> str | None:
    if not result.committed:
        return None
    opening = f"{COMMIT_SHA_KEY}: {result.commit_sha or _NOT_REPORTED}"
    if result.commit_sha is None:
        return f"{opening} — no {COMMIT_SHA_KEY}: line"
    flipped = result.plan_flipped
    if flipped is None or not (
        f"[x] **{word} {unit_id}** — " in flipped or flipped.startswith(ALREADY_FLIPPED_PREFIX)
    ):
        return f"{opening} — {PLAN_FLIPPED_KEY}: {flipped or _NOT_REPORTED}, not {word} {unit_id}"
    return None


def _last_error(stdout: str) -> str:
    cause = _NO_MESSAGE
    for line in stdout.splitlines():
        if line.startswith(_ERROR_PREFIX):
            cause = line[len(_ERROR_PREFIX) :]
    return cause


def flip_ledger_entry(repo_root: Path, state_dir: str, branch: str, entry: str) -> bool:
    if entry not in _FLIPPABLE_ENTRIES:
        raise ValueError(
            "flip_ledger_entry takes P1, P2, P3, A, A1.5g, A1.5f, A2g, A2f, Bg, Bm, C2g, C2m, C2f,"
            " C, E, G, Dd, Ds, Do, Dc, D, R3, RU, R4, RG, R5d, R5s, R5o, R5c or R5, not"
            f" '{entry}'"
        )
    path = ledger_path(repo_root, state_dir, branch)
    rel = path.relative_to(repo_root).as_posix()
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        raise RecordError(f"the ledger '{rel}' does not exist") from None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None
    open_line = OPEN_MARK + f"{entry}."
    resolved_lines = (DONE_MARK + f"{entry}.", SKIPPED_MARK + f"{entry}.")
    lines = text.split("\n")
    for index, line in enumerate(lines):
        if line.startswith(resolved_lines):
            return False
        if line.startswith(open_line):
            lines[index] = DONE_MARK + f"{entry}." + line[len(open_line) :]
            _replace(path, "\n".join(lines))
            return True
    raise RecordError(f"the ledger '{rel}' carries no {entry} line")


def _replace(path: Path, text: str) -> None:
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".progress.")
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(text.encode("utf-8"))
        os.chmod(temporary, _LEDGER_MODE)
        os.replace(temporary, path)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary)
        raise

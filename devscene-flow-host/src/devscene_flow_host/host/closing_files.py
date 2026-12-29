"""Which uncommitted closing files of a task run or a user-review round are the user's,
`users_closing_changes`, and which are the run's own, `runs_closing_changes`; and
`ClosingFilesRecord`, the digests of the bytes the run last left in them. The closing files are the
branch's statistics, improvement observations, clarification digest and run summary.

The rule:
- Branch `b`'s record is
  `<repo_root>/<stateDir>/.flow_walker_state/closing_files/<quote(b, safe="")>.json`, an object of
  repo-relative path to SHA-256. `note` stores a file's digest, or drops the path when no file is
  there, and `forget` drops it. Both take `RefusalStore`'s lock themselves, which is not re-entrant,
  so a caller never holds it around them. A record that does not decode reads as empty.
- A change is a path of `uncommitted_changes` that `stored_as_committed` does not name. One that is
  deleted, or no regular file, is the user's: the run never leaves a closing file so.
- Any other is the run's when the record holds its digest, or by its file's own rule:
  - the statistics, when the record has no digest for them and the row's saved walk stands at its
    writer or its commit. The row is the task run's or the round's, whichever graph `graphs`
    holds. A walk the store cannot read, or whose graph `graphs` lacks, counts as none;
  - the digest, when it is what `host/clarification_digest_step.py` → `_write_file` makes of
    `HEAD`'s text and the question files whose blocks it holds. Only this rule knows a digest a
    headless drive left;
  - the summary, when it is `HEAD`'s text, or a title line, and then one `TASK_RUN_HEADING` section,
    and `HEAD` holds no such section. With `review_round`, which both functions take, one or
    more sections may follow, none of them in `HEAD` and each at most once: the
    `TASK_RUN_HEADING` one, the `DOCS_CATALOG_HEADING` one, and those of rounds 1 to `review_round`,
    since a section whose commit was refused stays on disk and the next run adds its own below it;
  - the observations, when `Observations.users_edit` is false. With `review_round` it is asked with
    that round's label and entries, derived again by `host/round_closing_observations.py`, so the
    uncommitted block of an interrupted step is the run's. An error while deriving them, one
    condition's included, makes the file the user's.
- `runs_closing_changes` also names the run reports record, by its digest alone, since a user can
  write the same JSON. `users_closing_changes` never names it: no closing step writes it.
- Any other changed file is named by neither. A `RecordError` reading `HEAD` propagates.

What cannot be told apart, and counts as the run's:
- An edit of the statistics, a task run's or a round's, while their writer is out, or after a writer
  that was interrupted or that a headless run started.
- An edit inside an uncommitted section of the summary, a task run's, a docs catalog run's or a
  round's.
- An observation added in the run's own form that the observations' record holds.
- With `review_round`, an entry added under the round's label in the exact words the run would
  write.

What cannot be told apart, and counts as the user's:
- A digest a headless drive left, once a question file it quotes was edited, answered or archived.
- Statistics whose commit a headless drive was refused, once the row's walk is past its commit: only
  a drive typed in a terminal notes their digest.

Deliberately not covered:
- A version that is only staged, with `HEAD`'s bytes on disk.
- A change of a file's mode alone.
- A file git ignores: `uncommitted_changes` does not list it.
- When a digest is noted or forgotten, and asking the user: the caller's.
"""

import json
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Final
from urllib.parse import quote

from graphscene import Call, Dispatch, FlowGraph, Interrupt

from devscene_flow_host.host.clarification_digest import append_blocks
from devscene_flow_host.host.clarification_digest_step import clarification_digest_path
from devscene_flow_host.host.docs_progress import document_digest
from devscene_flow_host.host.observations import Observations, observations_path
from devscene_flow_host.host.phases import REVIEW_STATISTICS_PHASE, STATISTICS_PHASE
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.round_closing_observations import round_closing_block
from devscene_flow_host.host.statistics_step import statistics_path
from devscene_flow_host.host.store import STATE_DIRECTORY
from devscene_flow_host.host.users_changes import (
    added_headings,
    bytes_at_head,
    is_written_summary,
    plain_path,
    regular_bytes,
)
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.clarifications import read_question_files
from devscene_flow_host.records.digest_keys import digested_indices
from devscene_flow_host.records.git_tracked import stored_as_committed, uncommitted_changes
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.run_reports import (
    DOCS_CATALOG_HEADING,
    REVIEW_ROUND_HEADING,
    TASK_RUN_HEADING,
    holds_section,
    run_reports_path,
    run_summary_path,
)

CLOSING_FILES_DIRECTORY: Final = "closing_files"
_STATISTICS_PHASES: Final = (STATISTICS_PHASE, REVIEW_STATISTICS_PHASE)
# Named alike in both phases' graphs.
_STATISTICS_NODES: Final = ("write", "commit")


def closing_files_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    return (
        repo_root
        / state_dir
        / STATE_DIRECTORY
        / CLOSING_FILES_DIRECTORY
        / (quote(branch, safe="") + ".json")
    )


class ClosingFilesRecord:
    def __init__(self, repo_root: Path, state_dir: str, branch: str) -> None:
        self._repo_root = repo_root
        self._path = closing_files_path(repo_root, state_dir, branch)
        self._refusals = RefusalStore(repo_root, state_dir, branch)

    def read(self) -> dict[str, str]:
        try:
            document = json.loads(self._path.read_bytes())
        except (FileNotFoundError, ValueError):
            return {}
        if not isinstance(document, dict) or not all(
            isinstance(digest, str) for digest in document.values()
        ):
            return {}
        return document

    def note(self, rel: str) -> None:
        self._store(rel, document_digest(self._repo_root / rel))

    def forget(self, rel: str) -> None:
        self._store(rel, None)

    def _store(self, rel: str, digest: str | None) -> None:
        key = plain_path(rel)
        with self._refusals.lock():
            digests = self.read()
            if digests.get(key) == digest:
                return
            if digest is None:
                del digests[key]
            else:
                digests[key] = digest
            replace_file(self._path, json.dumps(digests).encode("utf-8"))


def users_closing_changes(
    repo_root: Path,
    state_dir: str,
    branch: str,
    *,
    main_repo: Path,
    home: str | None,
    observations: Observations,
    graphs: Mapping[str, FlowGraph],
    review_round: int | None = None,
) -> tuple[str, ...]:
    users, _ = _told_apart(
        repo_root,
        state_dir,
        branch,
        main_repo=main_repo,
        home=home,
        observations=observations,
        graphs=graphs,
        review_round=review_round,
    )
    return users


def runs_closing_changes(
    repo_root: Path,
    state_dir: str,
    branch: str,
    *,
    main_repo: Path,
    home: str | None,
    observations: Observations,
    graphs: Mapping[str, FlowGraph],
    review_round: int | None = None,
) -> tuple[str, ...]:
    _, runs = _told_apart(
        repo_root,
        state_dir,
        branch,
        main_repo=main_repo,
        home=home,
        observations=observations,
        graphs=graphs,
        review_round=review_round,
    )
    return runs


def _told_apart(
    repo_root: Path,
    state_dir: str,
    branch: str,
    *,
    main_repo: Path,
    home: str | None,
    observations: Observations,
    graphs: Mapping[str, FlowGraph],
    review_round: int | None = None,
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """The user's changed closing files, and the run's own changed files, each sorted."""
    digests = ClosingFilesRecord(repo_root, state_dir, branch).read()

    def relative(path: Path) -> str:
        return path.relative_to(repo_root).as_posix()

    statistics = plain_path(statistics_path(state_dir, branch))
    digest = plain_path(clarification_digest_path(state_dir, branch))
    summary = relative(run_summary_path(repo_root, state_dir, branch))
    rules: dict[str, Callable[[], bool]] = {
        statistics: lambda: (
            statistics not in digests
            and any(
                _writes_statistics(repo_root, branch, graphs.get(phase.flow))
                for phase in _STATISTICS_PHASES
            )
        ),
        digest: lambda: _is_written_digest(
            repo_root, state_dir, branch, digest, main_repo=main_repo, home=home
        ),
        summary: lambda: _is_runs_summary(repo_root, summary, review_round),
        relative(observations_path(repo_root, state_dir, branch)): lambda: _is_runs_observations(
            repo_root, state_dir, branch, observations, review_round
        ),
    }
    reports = relative(run_reports_path(repo_root, state_dir, branch))

    def is_noted(rel: str) -> bool:
        return rel in digests and document_digest(repo_root / rel) == digests[rel]

    found = [rel for rel in uncommitted_changes(repo_root) if rel in rules or rel == reports]
    unchanged = stored_as_committed(repo_root, found)
    users: list[str] = []
    runs: list[str] = []
    for rel in found:
        if rel in unchanged:
            continue
        regular = regular_bytes(repo_root / rel) is not None
        if rel == reports:
            if regular and is_noted(rel):
                runs.append(rel)
        elif regular and (is_noted(rel) or rules[rel]()):
            runs.append(rel)
        else:
            users.append(rel)
    return tuple(users), tuple(runs)


def _writes_statistics(repo_root: Path, branch: str, graph: FlowGraph | None) -> bool:
    if graph is None:
        return False
    try:
        saved = open_walker(repo_root, branch, graph).current()
    except ValueError:
        return False
    return isinstance(saved, (Dispatch, Call, Interrupt)) and saved.node in _STATISTICS_NODES


def _is_runs_observations(
    repo_root: Path,
    state_dir: str,
    branch: str,
    observations: Observations,
    review_round: int | None,
) -> bool:
    if review_round is None:
        return not observations.users_edit()
    block = round_closing_block(repo_root, state_dir, branch, review_round)
    return block is not None and not observations.users_edit(*block)


def _is_written_digest(
    repo_root: Path, state_dir: str, branch: str, rel: str, *, main_repo: Path, home: str | None
) -> bool:
    on_disk = regular_bytes(repo_root / rel)
    head = bytes_at_head(repo_root, rel) or b""
    if on_disk is None or on_disk == head:
        return False
    held = digested_indices(on_disk.decode("utf-8", errors="surrogateescape"))
    questions = [
        question
        for question in read_question_files(repo_root, state_dir, branch)
        if question.index in held
    ]
    clean = machine_path_cleaner(worktree=str(repo_root), main_repo=str(main_repo), home=home)
    written = append_blocks(head.decode("utf-8", errors="surrogateescape"), questions, clean)
    return on_disk == written.encode("utf-8", errors="surrogateescape")


def _is_runs_summary(repo_root: Path, rel: str, review_round: int | None) -> bool:
    head = (bytes_at_head(repo_root, rel) or b"").decode("utf-8", errors="surrogateescape")
    if review_round is None:
        return not holds_section(head, TASK_RUN_HEADING) and is_written_summary(
            repo_root, rel, TASK_RUN_HEADING
        )
    added = added_headings(repo_root, rel)
    if added is None or len(set(added)) != len(added):
        return False
    written = {
        TASK_RUN_HEADING,
        DOCS_CATALOG_HEADING,
        *(REVIEW_ROUND_HEADING.format(number=number) for number in range(1, review_round + 1)),
    }
    return all(heading in written and not holds_section(head, heading) for heading in added)

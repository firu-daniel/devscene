"""`CatalogSummary`, which writes a docs catalog run's section of the branch's run summary and
commits it.

The rule: each method answers only `Completed`, whatever was refused, missing or unreadable, and
each is safe to run again. A section that could not be written or committed never stops the run. A
landed commit whose push was held is noted on the row's `HeldPushLatch` by `report_push` and changes
no answer.
- `HEAD` decides whether the section exists: `records/run_reports.py` → `holds_section` over the
  summary `HEAD` holds. A section on disk alone is not committed yet.
- `write` is `NOTHING_OUTCOME`, with no push and no script call, when `phases.docs` is not `True` in
  the run copy or `HEAD` holds the section. Otherwise `host/push_points.py` → `push_waiting_commits`
  runs first, so the section counts as unpushed only the commits that stay local; that push changes
  no answer. Then `host/summary_script.py` → `write_summary` runs with `WRITE_DOCS_VERB`, each line
  of its section is narrated, and the answer is `WRITTEN_OUTCOME`, also for a section an ended drive
  left on disk. Any `Exception` is `NOT_WRITTEN_LINE` and `NOT_WRITTEN_OUTCOME`.
- `commit` makes the pushed `run-summary` commit through `host/commit_points.py` →
  `commit_artifact_twice`. It is `COMMITTED_OUTCOME` exactly when `HEAD` holds the section
  afterwards, whatever the wrapper reported. Anything else is `NOT_COMMITTED_LINE` and
  `NOT_COMMITTED_OUTCOME`.
- After either failure the summary goes back to its bytes at `HEAD` and is unstaged, so no later
  commit carries it. A summary `HEAD` does not hold stays on disk, untracked, for the next launch to
  commit. A failure to put it back is `NOT_PUT_BACK_LINE` and changes no answer.
- Every cause is one line, free of this machine's paths. The script and the commit wrapper come from
  the main checkout.

Deliberately not covered:
- Whether an entry is still open: the graph's, and the script refuses one.
- What the section says: `run-summary.sh`'s.
"""

import asyncio
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Final

from graphscene import Completed

from devscene_flow_host.host.catalog_commits import CATALOG_PHASE
from devscene_flow_host.host.commit_points import (
    CommitResult,
    commit_artifact_twice,
    commit_wrapper_path,
)
from devscene_flow_host.host.docs_files import unstage
from devscene_flow_host.host.entry_ticks import NOT_COMMITTED_OUTCOME, log_landed, report_push
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME
from devscene_flow_host.host.push_points import HeldPushLatch, push_waiting_commits
from devscene_flow_host.host.put_back import put_back_to_head
from devscene_flow_host.host.run_complete_step import (
    NOT_WRITTEN_OUTCOME,
    NOTHING_OUTCOME,
    RUN_SUMMARY_ARTIFACT,
    WRITTEN_OUTCOME,
)
from devscene_flow_host.host.summary_script import WRITE_DOCS_VERB, write_summary
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text
from devscene_flow_host.records.ledger import RUN_COMPLETE_ENTRY
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.run_reports import (
    DOCS_CATALOG_HEADING,
    holds_section,
    run_summary_path,
)
from devscene_flow_host.records.text import encodable_line

SECTION_COMMITTED_LINE: Final = "{phase}: run summary section committed: {sha} {subject}"
SECTION_LANDED_ANYWAY_LINE: Final = (
    f"{CATALOG_PHASE}: the {RUN_SUMMARY_ARTIFACT} commit landed although the commit wrapper "
    "reported an error"
)
NOT_WRITTEN_LINE: Final = f"{CATALOG_PHASE}: the run summary section was not written: {{cause}}"
NOT_COMMITTED_LINE: Final = f"{CATALOG_PHASE}: the run summary section was not committed: {{cause}}"
NOT_PUT_BACK_LINE: Final = f"{CATALOG_PHASE}: the run summary was not put back: {{cause}}"
NOT_AT_HEAD_CAUSE: Final = "HEAD holds no such section after the commit"


class CatalogSummary:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        environ: Mapping[str, str],
        narrate: Callable[[str], None],
        observations: Observations,
        latch: HeldPushLatch,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._branch = branch
        self._environ = environ
        self._narrate = narrate
        self._observations = observations
        self._latch = latch
        self._take_out_paths = machine_path_cleaner(
            worktree=str(repo_root), main_repo=str(main_repo), home=environ.get("HOME")
        )
        self._rel = run_summary_path(repo_root, state_dir, branch).relative_to(repo_root).as_posix()

    async def write(self) -> Completed:
        try:
            if not await asyncio.to_thread(self._owed):
                return Completed(NOTHING_OUTCOME)
            await push_waiting_commits(self._main_repo, self._repo_root)
            answer = await write_summary(
                self._main_repo,
                self._repo_root,
                self._branch,
                self._environ,
                verb=WRITE_DOCS_VERB,
            )
        except Exception as error:
            self._narrate(NOT_WRITTEN_LINE.format(cause=self._cause(error)))
            await self._put_back()
            return Completed(NOT_WRITTEN_OUTCOME)
        for line in answer.section:
            self._narrate(line)
        return Completed(WRITTEN_OUTCOME)

    async def commit(self) -> Completed:
        result: CommitResult | None = None
        cause = NOT_AT_HEAD_CAUSE
        try:
            wrapper = await asyncio.to_thread(commit_wrapper_path, self._main_repo)
            result = await commit_artifact_twice(
                wrapper, self._repo_root, RUN_SUMMARY_ARTIFACT, landed=self._landed, push=True
            )
        except Exception as error:
            cause = self._cause(error)
        if not await self._landed():
            self._narrate(NOT_COMMITTED_LINE.format(cause=cause))
            await self._put_back()
            return Completed(NOT_COMMITTED_OUTCOME)
        if result is None:
            self._narrate(SECTION_LANDED_ANYWAY_LINE)
        else:
            log_landed(
                SECTION_COMMITTED_LINE,
                RUN_COMPLETE_ENTRY,
                result,
                self._narrate,
                phase=CATALOG_PHASE,
            )
            report_push(
                RUN_COMPLETE_ENTRY,
                result,
                self._narrate,
                self._observations,
                self._latch,
                phase=CATALOG_PHASE,
            )
        return Completed(COMMITTED_OUTCOME)

    def _owed(self) -> bool:
        return read_config(self._repo_root).phases["docs"] is True and not self._at_head()

    def _at_head(self) -> bool:
        text = committed_text(self._repo_root, self._rel)
        return text is not None and holds_section(text, DOCS_CATALOG_HEADING)

    async def _landed(self) -> bool:
        try:
            return await asyncio.to_thread(self._at_head)
        except (RecordError, OSError):
            return False

    async def _put_back(self) -> None:
        try:
            await asyncio.to_thread(self._put_back_and_unstage)
        except Exception as error:
            self._narrate(NOT_PUT_BACK_LINE.format(cause=self._cause(error)))

    def _put_back_and_unstage(self) -> None:
        try:
            put_back_to_head(self._repo_root, self._rel)
        finally:
            unstage(self._repo_root, [self._rel])

    def _cause(self, error: Exception) -> str:
        return self._take_out_paths(encodable_line(str(error))).strip() or type(error).__name__

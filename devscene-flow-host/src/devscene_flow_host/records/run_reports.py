"""Reads the run reports record, `<state_dir>/run_summaries/<branch>_reports.json`: what each
reporting agent's returns carried for the run summary.

The rule: no bash reader of this record exists; `host/run_reports.py` → `record_report` is its one
writer. The record is `{"reports": {"<agent>": {"returns": <int ≥ 1>, "corpus_staleness":
[<str>, …]}}}`, each agent one of `REPORTERS`. `REPORTING_OUTCOMES` is the one table of which
outcomes of each reporter's return carry a report, for both writing routes; its keys equal
`REPORTERS`. `read_agent_reports` reads it into one `AgentReport`
per agent present, `{}` when there is no file. `read_run_reports` tells the plan writer's three
states apart: `NotReported` with no file or no `task-plan-writer` key, `NoneReported` when that
key's `corpus_staleness` is empty, `Reported` otherwise; `reviewers` maps `branch-reviewer` and
`skeptic-reviewer` to their entries, `()` when absent. A file that is not that shape is a
`RecordError` naming the file and the cause: not UTF-8 JSON, not an object, no `reports` object, an
unknown agent key, an agent that is not an object, a `returns` that is not an integer of at least 1,
a `corpus_staleness` that is not an array, a non-string entry. It returns values and decides nothing
with them. `DOCS_CATALOG_HEADING` is the one spelling in Python of the heading of a docs catalog
run's section in the run summary; its shell mirror is `cli/templates/scripts/lib/harness-run-lib.sh`
→ `HR_DOCS_SUMMARY_HEADING`. `TASK_RUN_HEADING` is the heading of a task run's section there; its
shell mirror is the literal in `cli/templates/scripts/remote-run.sh`. `REVIEW_ROUND_HEADING`, filled
with the round's number, is the heading of a user-review round's section there. `holds_section` is
the one test of whether a summary's text holds a section: a line equal to the heading, never one
that only starts with it.

Deliberately not checked:
- A key inside an agent's object other than `returns` and `corpus_staleness`: it is ignored.
- A repeated or multi-line entry: the writer never writes one, and the reader passes it on.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final

from devscene_flow_host.records.errors import RecordError

RUN_SUMMARY_DIRECTORY: Final = "run_summaries"
PLAN_WRITER: Final = "task-plan-writer"
BRANCH_REVIEWER: Final = "branch-reviewer"
SKEPTIC_REVIEWER: Final = "skeptic-reviewer"
REPORTERS: Final = (PLAN_WRITER, BRANCH_REVIEWER, SKEPTIC_REVIEWER)
REVIEWERS: Final = (BRANCH_REVIEWER, SKEPTIC_REVIEWER)
REPORTING_OUTCOMES: Final[Mapping[str, frozenset[str]]] = MappingProxyType(
    {
        PLAN_WRITER: frozenset({"returned"}),
        BRANCH_REVIEWER: frozenset({"returned"}),
        SKEPTIC_REVIEWER: frozenset({"PASS", "FAIL"}),
    }
)
REPORTS_KEY: Final = "reports"
RETURNS_KEY: Final = "returns"
CORPUS_STALENESS_KEY: Final = "corpus_staleness"
OUTCOME_KEY: Final = "outcome"
DOCS_CATALOG_HEADING: Final = "## Docs catalog run"
TASK_RUN_HEADING: Final = "## Task run"
REVIEW_ROUND_HEADING: Final = "## User-review round {number}"


def run_reports_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    return repo_root / state_dir / RUN_SUMMARY_DIRECTORY / f"{branch}_reports.json"


def run_summary_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    return repo_root / state_dir / RUN_SUMMARY_DIRECTORY / f"{branch}.md"


def holds_section(text: str, heading: str) -> bool:
    return heading in text.split("\n")


@dataclass(frozen=True)
class NotReported:
    pass


@dataclass(frozen=True)
class NoneReported:
    pass


@dataclass(frozen=True)
class Reported:
    entries: tuple[str, ...]


@dataclass(frozen=True)
class AgentReport:
    returns: int
    corpus_staleness: tuple[str, ...]


@dataclass(frozen=True)
class RunReports:
    plan_writer: NotReported | NoneReported | Reported
    reviewers: Mapping[str, tuple[str, ...]]


def read_agent_reports(repo_root: Path, state_dir: str, branch: str) -> Mapping[str, AgentReport]:
    path = run_reports_path(repo_root, state_dir, branch)
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return MappingProxyType({})
    try:
        document = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise RecordError(f"{path}: not valid JSON") from None
    if not isinstance(document, dict):
        raise RecordError(f"{path}: not a JSON object")
    reports = document.get(REPORTS_KEY)
    if not isinstance(reports, dict):
        raise RecordError(f"{path}: {REPORTS_KEY} is not an object")
    return MappingProxyType(
        {agent: _agent_report(path, agent, value) for agent, value in reports.items()}
    )


def _agent_report(path: Path, agent: str, value: object) -> AgentReport:
    if agent not in REPORTERS:
        raise RecordError(f"{path}: unknown agent '{agent}'")
    if not isinstance(value, dict):
        raise RecordError(f"{path}: {agent} is not an object")
    returns = value.get(RETURNS_KEY)
    if isinstance(returns, bool) or not isinstance(returns, int) or returns < 1:
        raise RecordError(f"{path}: {agent} {RETURNS_KEY} is not an integer of at least 1")
    entries = value.get(CORPUS_STALENESS_KEY)
    if not isinstance(entries, list):
        raise RecordError(f"{path}: {agent} {CORPUS_STALENESS_KEY} is not an array")
    if not all(isinstance(entry, str) for entry in entries):
        raise RecordError(f"{path}: {agent} {CORPUS_STALENESS_KEY} holds a non-string entry")
    return AgentReport(returns, tuple(entries))


def read_run_reports(repo_root: Path, state_dir: str, branch: str) -> RunReports:
    reports = read_agent_reports(repo_root, state_dir, branch)
    plan_writer: NotReported | NoneReported | Reported
    writer = reports.get(PLAN_WRITER)
    if writer is None:
        plan_writer = NotReported()
    elif not writer.corpus_staleness:
        plan_writer = NoneReported()
    else:
        plan_writer = Reported(writer.corpus_staleness)
    reviewers = {
        agent: report.corpus_staleness if (report := reports.get(agent)) is not None else ()
        for agent in REVIEWERS
    }
    return RunReports(plan_writer, MappingProxyType(reviewers))

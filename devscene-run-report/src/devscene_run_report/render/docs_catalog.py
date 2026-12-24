"""The run summary's section for a docs catalog run: `render_docs_catalog_section` turns the run's
facts into it, and `run_summary.append_section` adds it under `DOCS_CATALOG_HEADING`.

The rule: `render_docs_catalog_section` is pure and fills `summary_templates/docs_catalog.md` in one
pass, every value and every list item flattened to one line and every `Unreadable` rendered in each
line that uses the fact. The outcome, dispatch-additions, unpushed and unreadable forms are
`run_summary`'s; the forms only this section has are here. The heading line and the `**Outcome:** `
line are what other readers find the section and its outcome by, so neither changes form.

Deliberately not covered:
- An unfinished run: `records/docs_catalog_run.py` → `require_finished_checklist` refuses it, so the
  outcome here is always the ready form.
- Reading any record, and appending or committing the section.
"""

from typing import Final

from devscene_flow_host.records.config import CONFIG_FILENAME
from devscene_flow_host.records.run_reports import DOCS_CATALOG_HEADING
from devscene_flow_host.records.text import one_line

from devscene_run_report.records.docs_catalog_run import (
    CatalogDocuments,
    DocsCatalogRun,
    RegisterEntries,
)
from devscene_run_report.records.phase_ledger import LedgerOutcome, NotEnabled, Unreadable
from devscene_run_report.records.task_run_review import Delivery
from devscene_run_report.render.run_summary import (
    dispatch_additions_line,
    fill_template,
    outcome_line,
    summary_template,
    unpushed_text,
    unreadable_text,
)

DOCS_CATALOG_TEMPLATE: Final = "docs_catalog.md"
_FINISHED: Final = LedgerOutcome(ready=True, unresolved=())


def render_docs_catalog_section(run: DocsCatalogRun, *, branch: str) -> str:
    values = {
        "heading": DOCS_CATALOG_HEADING,
        "outcome": outcome_line(_FINISHED, run.delivery, branch),
        "documents": _documents(run.documents),
        "needs_review": _register(run.needs_review),
        "parity_gaps": _register(run.parity_gaps),
        "dispatch_additions": dispatch_additions_line(run.dispatch_additions),
        "owed_before": _owed_before(run.needs_review, run.delivery, branch),
    }
    return fill_template(summary_template(DOCS_CATALOG_TEMPLATE), values)


def _documents(fact: CatalogDocuments | Unreadable) -> str:
    if isinstance(fact, Unreadable):
        return unreadable_text(fact)
    line = f"{fact.written} of {fact.total} checklist entries written"
    if fact.already > 0:
        line += f"; {fact.already} already ticked before this run"
    return line


def _register(fact: RegisterEntries | NotEnabled | Unreadable) -> str:
    if isinstance(fact, Unreadable):
        return unreadable_text(fact)
    if isinstance(fact, NotEnabled):
        return one_line(
            f"not enabled (authority: `phases.{fact.phase}` is not `true` in {CONFIG_FILENAME})"
        )
    if not fact.entries:
        if fact.gone > 0:
            return one_line(f"{fact.gone} recorded and no longer in {fact.path}")
        return "none recorded"
    line = f"{len(fact.entries)} recorded → {fact.path}"
    if fact.gone > 0:
        line += f"; {fact.gone} more recorded and no longer in the file"
    return one_line(line)


def _owed_before(
    needs_review: RegisterEntries | Unreadable, delivery: Delivery | Unreadable, branch: str
) -> str:
    label = "- **Documents that need a person's review:**"
    if isinstance(needs_review, Unreadable):
        lines = [f"{label} {unreadable_text(needs_review)}"]
    elif needs_review.entries:
        lines = [label, *(f"  - {one_line(entry)}" for entry in needs_review.entries)]
    else:
        lines = [f"{label} none"]
    lines.append(one_line(f"- **Unpushed commits:** {unpushed_text(delivery, branch)}"))
    return "\n".join(lines)

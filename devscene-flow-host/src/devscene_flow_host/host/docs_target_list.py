"""`targets_section` and `nothing_section`, a run's section of the documentation target list,
`with_section`, the list's text with that section added, and what an edit of an entry is built from:
`target_entry`, `marked` and `cause_line`.

The rule: this docstring and the templates of `docs_survey_templates/` own the list's format, which
`records/docs_targets.py` reads.
- A section's heading is `## Survey — task` for the task run and `## Survey — user_review round <n>`
  for a user-review round; nothing else in it depends on the run.
- A section is added only at the end of the list, and an earlier one is never deleted.
- `surveyed` is the full id of the commit the section's survey ended at.
- An entry's mark is `[ ]` for an open target, `[x]` for a document written and committed, and `[-]`
  for a skipped target, whose `cause` line says why. A `[-]` entry is never tried again.
- An entry's path is repo-relative. The one other value is `none`, only on a `[-]` entry, for a
  missed document that names no single file.
- All fixed text but the heading is in `docs_survey_templates/`, package data less its one trailing
  newline. Each template's tokens are replaced in one pass, so a token inside a value stays literal.
- Every value is flattened by `one_line` and stripped, then checked. Anything the reader would
  refuse or misread is a `ValueError` with a one-line message: no targets, an action other than
  `new` or `update`, a slug that is empty or holds a backtick, an empty path, the path `none` on an
  open entry, an empty reason, a slug given twice, an empty cause.
- `target_entry` is one entry: open with no `cause`, skipped with one.
- `with_section` keeps the existing text as an exact prefix, adding only the line breaks that put a
  blank line before the section, and ends the result in one newline. With no text, `None` or empty,
  it opens the list with its title.

Deliberately not covered:
- Reading, writing and committing the list: this module does no I/O beyond its own templates.
- Whether the text already has a section for this run, which the caller decides.
- Changing an entry a list already holds: `host/docs_target_edits.py`'s.
- The `surveyed` value, which the reader does not check.
"""

import functools
from collections.abc import Sequence
from dataclasses import dataclass
from importlib.resources import files
from typing import Final

from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.records.docs_targets import (
    ENTRY_PREFIX,
    NO_PATH,
    OPEN_MARK,
    SKIPPED_MARK,
    SURVEY_HEADING_PREFIX,
    TASK_RUN,
)
from devscene_flow_host.records.text import one_line

DOCS_SURVEY_TEMPLATE_DIRECTORY: Final = "docs_survey_templates"
LIST_TITLE_TEMPLATE: Final = "list_title.md"
SECTION_TARGETS_TEMPLATE: Final = "section_targets.md"
TARGET_TEMPLATE: Final = "target.md"
SECTION_NONE_TEMPLATE: Final = "section_none.md"
CAUSE_TEMPLATE: Final = "cause.md"
INDEX_FILENAME: Final = "INDEX.md"
TARGET_ACTIONS: Final = ("new", "update")


@dataclass(frozen=True)
class SurveyTarget:
    action: str
    slug: str
    output_path: str
    reason: str
    hints: str


@functools.cache
def docs_survey_template(name: str) -> str:
    resource = files("devscene_flow_host.host") / DOCS_SURVEY_TEMPLATE_DIRECTORY / name
    return resource.read_bytes().decode("utf-8").removesuffix("\n")


def targets_section(surveyed: str, targets: Sequence[SurveyTarget], *, run: str = TASK_RUN) -> str:
    if not targets:
        raise ValueError("a targets section needs at least one target")
    entries: list[str] = []
    slugs: set[str] = set()
    for target in targets:
        slug = _clean(target.slug)
        if slug in slugs:
            raise ValueError(f"the slug '{slug}' is given twice")
        slugs.add(slug)
        entries.append(target_entry(target))
    values = {
        "heading": f"{SURVEY_HEADING_PREFIX}{run}",
        "surveyed": _clean(surveyed),
        "entries": "\n".join(entries),
    }
    return render_loop_template(docs_survey_template(SECTION_TARGETS_TEMPLATE), values)


def nothing_section(surveyed: str, reason: str, *, run: str = TASK_RUN) -> str:
    cleaned = _clean(reason)
    if not cleaned:
        raise ValueError("a survey with nothing to document needs a reason")
    values = {
        "heading": f"{SURVEY_HEADING_PREFIX}{run}",
        "surveyed": _clean(surveyed),
        "reason": cleaned,
    }
    return render_loop_template(docs_survey_template(SECTION_NONE_TEMPLATE), values)


def with_section(text: str | None, branch: str, section: str) -> str:
    existing = text or render_loop_template(
        docs_survey_template(LIST_TITLE_TEMPLATE), {"branch": _clean(branch)}
    )
    body = section.rstrip("\n")
    return f"{existing}{_gap(existing)}{body}\n"


def target_entry(target: SurveyTarget, cause: str | None = None) -> str:
    slug = _clean(target.slug)
    action, path = _clean(target.action), _clean(target.output_path)
    reason, hints = _clean(target.reason), _clean(target.hints)
    if not slug:
        raise ValueError("a target has an empty slug")
    if "`" in slug:
        raise ValueError(f"the slug '{slug}' holds a backtick")
    if action not in TARGET_ACTIONS:
        raise ValueError(f"the target '{slug}' has the action '{action}', not new or update")
    if not path:
        raise ValueError(f"the target '{slug}' has an empty path")
    if path == NO_PATH and cause is None:
        raise ValueError(f"the target '{slug}' has the path '{NO_PATH}'")
    if not reason:
        raise ValueError(f"the target '{slug}' has an empty reason")
    values = {
        "slug": slug,
        "action": action,
        "output_path": path,
        "reason": reason,
        "hints": f" {hints}" if hints else "",
    }
    entry = render_loop_template(docs_survey_template(TARGET_TEMPLATE), values)
    if cause is None:
        return entry
    return f"{marked(entry, SKIPPED_MARK)}\n{cause_line(cause)}"


def marked(entry: str, mark: str) -> str:
    return f"{ENTRY_PREFIX}{mark}{entry[len(ENTRY_PREFIX) + len(OPEN_MARK) :]}"


def cause_line(cause: str) -> str:
    cleaned = _clean(cause)
    if not cleaned:
        raise ValueError("a skipped target needs a cause")
    return render_loop_template(docs_survey_template(CAUSE_TEMPLATE), {"cause": cleaned})


def _gap(existing: str) -> str:
    if existing.endswith("\n\n"):
        return ""
    return "\n" if existing.endswith("\n") else "\n\n"


def _clean(value: str) -> str:
    return one_line(value).strip()

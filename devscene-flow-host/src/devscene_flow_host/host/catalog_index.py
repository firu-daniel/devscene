"""Which entry of a docs catalog run's checklist is the `INDEX`, `is_index`, and the title its
document carries, `index_title`.

The rule: the documentation index has one slug and one path rule, `host/docs_target_edits.py` →
`INDEX_SLUG` and `index_path`, and this module states neither again.
- An entry whose box line has a path is the `INDEX` exactly when that path is `index_path`'s. Its
  slug, type and title are not read: a feature document may have the slug `index`.
- An entry whose box line names no path is the `INDEX` only when that line, less the backticks and
  blanks around it, is the index's slug in any letter case.
- The title's project is `projectName`, else the main checkout's directory name, as
  `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_project_name` falls back. It is never the run
  copy's directory name, which carries the branch.

Deliberately not covered:
- Whether the entry is the checklist's final one, and whether it is ticked: the caller's.
"""

import string
from pathlib import Path, PurePosixPath
from typing import Final

from devscene_flow_host.host.docs_target_edits import INDEX_SLUG, index_path
from devscene_flow_host.records.docs_checklist import ChecklistEntry
from devscene_flow_host.records.text import one_line

INDEX_TITLE: Final = "{project} Docs Index"
_AROUND_SLUG: Final = f"`{string.whitespace}"


def index_title(project_name: str | None, main_repo: Path) -> str:
    project = main_repo.name if project_name is None else project_name
    return INDEX_TITLE.format(project=one_line(project))


def is_index(entry: ChecklistEntry, docs_root: str) -> bool:
    if len(entry.key) == 2:
        return PurePosixPath(entry.key[1]) == index_path(docs_root)
    return entry.key[0].strip(_AROUND_SLUG).lower() == INDEX_SLUG

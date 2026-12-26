"""Decides from a branch's changed paths whether it needs a docs survey.

The rule: this is `plugin/instructions/docs_phase_instructions.md` → `### Paths that need no
survey`, kept equal to it by `tests/test_docs_survey_agreement.py`. `needs_survey` is true when any
name is neither under a directory of `NO_SURVEY_DIRECTORIES` nor has a file name of
`NO_SURVEY_FILE_NAMES`, so a path it cannot place is surveyed. A directory whose configured value is
unset, empty or `.` covers nothing.

Deliberately not covered:
- Reading the changed paths: `records/survey_range.py` → `read_survey_range`.
- Writing the target list, dispatching the survey and committing.
"""

from collections.abc import Sequence
from fnmatch import fnmatchcase
from typing import Final

from devscene_flow_host.records.config import HarnessConfig

_STATE_DIR_ENTRY: Final = "<state_dir>/"
_DOCS_ROOT_ENTRY: Final = "<docs_root>/"
_SCRIPTS_DIR_ENTRY: Final = "<scripts_dir>/"
NO_SURVEY_DIRECTORIES: Final = (
    _STATE_DIR_ENTRY,
    _DOCS_ROOT_ENTRY,
    _SCRIPTS_DIR_ENTRY,
    ".claude/",
    ".github/workflows/",
)
NO_SURVEY_FILE_NAMES: Final = (
    "*.test.*",
    "devscene.config.json",
    "package-lock.json",
    "npm-shrinkwrap.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "bun.lock",
    "bun.lockb",
    "uv.lock",
    "poetry.lock",
    "Pipfile.lock",
    "Cargo.lock",
    "Gemfile.lock",
    "composer.lock",
    "go.sum",
)


def needs_survey(names: Sequence[str], config: HarnessConfig) -> bool:
    directories = _covering_directories(config)
    return any(not name.startswith(directories) and not _has_listed_name(name) for name in names)


def _covering_directories(config: HarnessConfig) -> tuple[str, ...]:
    configured = {
        _STATE_DIR_ENTRY: config.state_dir,
        _DOCS_ROOT_ENTRY: config.docs_root,
        _SCRIPTS_DIR_ENTRY: config.scripts_dir,
    }
    values = ((configured.get(entry, entry) or "").rstrip("/") for entry in NO_SURVEY_DIRECTORIES)
    return tuple(f"{value}/" for value in values if value not in ("", "."))


def _has_listed_name(name: str) -> bool:
    file_name = name.rsplit("/", 1)[-1]
    return any(fnmatchcase(file_name, pattern) for pattern in NO_SURVEY_FILE_NAMES)

"""Reads `endOfRunChecks` from `devscene.config.json` into `EndOfRunCheck` values.

The rule: `read_end_of_run_checks` returns the configured entries in order, each with its `name`,
`check` and `fix` as written. No bash reader of the entries exists, so their shape is
`schemas/devscene.config.schema.json`'s; an absent, `null` or empty list is `()`. A value that is
not an array, an entry without string `name`, `check` and `fix`, and a `check` or `fix` that is
absolute or has a `..` segment are each a `RecordError`: the caller runs both paths outside the
sandbox. It returns values and decides nothing about them.

Deliberately not covered:
- `helpers`, which only the permission profile uses.
- Whether a script exists, and the rest of the schema: its patterns, unique names, unknown keys.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.records.config import CONFIG_FILENAME, read_config_document
from devscene_flow_host.records.errors import RecordError

END_OF_RUN_CHECKS_KEY: Final = "endOfRunChecks"


@dataclass(frozen=True)
class EndOfRunCheck:
    """`check` and `fix` are repo-relative script paths."""

    name: str
    check: str
    fix: str


def read_end_of_run_checks(repo_root: Path) -> tuple[EndOfRunCheck, ...]:
    value = read_config_document(repo_root).get(END_OF_RUN_CHECKS_KEY)
    if value is None:
        return ()
    if not isinstance(value, list):
        raise RecordError(f"{CONFIG_FILENAME}: {END_OF_RUN_CHECKS_KEY} is not an array")
    return tuple(_check(entry, index) for index, entry in enumerate(value))


def _check(entry: object, index: int) -> EndOfRunCheck:
    where = f"{CONFIG_FILENAME}: {END_OF_RUN_CHECKS_KEY}[{index}]"
    if isinstance(entry, dict):
        name, check, fix = (entry.get(key) for key in ("name", "check", "fix"))
        if isinstance(name, str) and isinstance(check, str) and isinstance(fix, str):
            for key, script in (("check", check), ("fix", fix)):
                if script.startswith("/"):
                    raise RecordError(f"{where}.{key} is an absolute path")
                if ".." in script.split("/"):
                    raise RecordError(f"{where}.{key} has a '..' segment")
            return EndOfRunCheck(name=name, check=check, fix=fix)
    raise RecordError(f"{where} is not a {{name, check, fix}} object")

"""Reads `devscene.config.json` into a `HarnessConfig`.

The rule: `read_config` reads eleven keys, `defaultBranch`, `stateDir`, `scriptsDir`, `phases`,
`layers`, `commands.typecheck`, `commands.devServer`, `docs.root`, `projectName`,
`parity.referenceName` and `qa.portSeed`, and refuses a configuration with no `defaultBranch`, as
`hr_config_load` does; a `defaultBranch` that is not a string is a `RecordError`.
`stateDir`, `scriptsDir` and `phases` are read as the bash walker's reader reads them in
`cli/templates/scripts/lib/harness-run-lib.sh`: `stateDir` as `hr_config_dir` / `hr_state_dir`,
`scriptsDir` as `hr_scripts_dir`, `phases` as `hr_phase_enabled`. `layers` is read into
`LayerConfig` values in order; no bash reader of `layers[]` exists, so its shape is
`schemas/devscene.config.schema.json`'s, and an absent or `null` `layers` is `()`.
`commands.typecheck` and `commands.devServer` are each a string as `hr_command` reads one, `None`
when unset, else a `RecordError`.
`qa.portSeed` has no bash reader, so its shape is the schema's. Without an integer there it is
`DEFAULT_QA_PORT_SEED`, never a `RecordError`, since a run with the qa phase off reads this file
too.
`docs.root` has no bash reader, so its shape is the schema's, read with trailing `/` removed; an
absent `docs`, a `docs` that is not an object, and a `root` that is not a string or is empty once
stripped are each `None`, never a `RecordError`, since a run with the docs phase off reads this
file too.
`projectName`'s bash reader is `hr_project_name`, whose fallback to the repository directory's name
is the caller's here. `parity.referenceName` has no bash reader, so its shape is the schema's. Each
is `None` when absent, empty or not a string, or under a `parity` that is not an object, never a
`RecordError`.
It reads values and decides nothing about what they mean to the walk.
`read_config_document` is the file parsed to its top-level object, for a reader of one key whose
malformed value must not break `read_config`'s callers.

Deliberately not checked:
- Every other key. `endOfRunChecks` is `records/end_of_run_checks.py`'s.
- Whether `stateDir` is a safe repo-relative path, which is the schema's.
- Whether `scriptsDir` is a safe repo-relative path, which is the schema's.
- Whether `qa.portSeed` is in the schema's range.
- Whether `layers` holds a catch-all `"."` row, or an entry's keys beyond `name`, `path` and
  `conventions`, which are the schema's.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final

from devscene_flow_host.records.errors import RecordError

CONFIG_FILENAME: Final = "devscene.config.json"
# The schema's default `devscene/`, normalised as `hr_state_dir` normalises it.
DEFAULT_STATE_DIR: Final = "devscene"
# The schema's default `devscene-scripts/`, normalised as `hr_config_dir` normalises it.
DEFAULT_SCRIPTS_DIR: Final = "devscene-scripts"
# The phases `hr_phase_enabled` accepts.
PHASES: Final = ("parity", "qa", "docs")
# `run-test-suite.sh` → `TYPECHECK_NONE_SENTINEL`: the trimmed `commands.typecheck` that runs no
# typecheck.
TYPECHECK_NONE: Final = "<none>"
# The schema's default.
DEFAULT_QA_PORT_SEED: Final = 3001


@dataclass(frozen=True)
class LayerConfig:
    name: str
    path: str
    conventions: str


@dataclass(frozen=True)
class HarnessConfig:
    """`state_dir` and `scripts_dir` are repo-relative with no trailing `/`. `phases` holds
    exactly the `PHASES` keys, in that order: `True` on, `False` off, `None` unresolvable.
    `typecheck_command` is `commands.typecheck` and `dev_server_command` is `commands.devServer`,
    each as written, `None` when unset.
    `docs_root` is `docs.root` with no trailing `/`, `None` when unset or unusable.
    `project_name` is `projectName` and `reference_name` is `parity.referenceName`, each `None` when
    unset or unusable."""

    state_dir: str
    scripts_dir: str
    default_branch: str
    phases: Mapping[str, bool | None]
    layers: tuple[LayerConfig, ...] = ()
    typecheck_command: str | None = None
    docs_root: str | None = None
    project_name: str | None = None
    reference_name: str | None = None
    dev_server_command: str | None = None
    qa_port_seed: int = DEFAULT_QA_PORT_SEED


def read_config_document(repo_root: Path) -> dict[str, object]:
    path = repo_root / CONFIG_FILENAME
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        raise RecordError(f"no {CONFIG_FILENAME} at {repo_root}") from None
    try:
        document = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise RecordError(f"{path}: not valid JSON") from None
    if not isinstance(document, dict):
        raise RecordError(f"{path}: not a JSON object")
    return document


def read_config(repo_root: Path) -> HarnessConfig:
    path = repo_root / CONFIG_FILENAME
    document = read_config_document(repo_root)
    # The shapes `hr_config_load` does not emit; any other value passes through its `tostring`.
    default_branch = document.get("defaultBranch")
    if default_branch in (None, "", "null"):
        raise RecordError(f"{path}: no defaultBranch")
    if not isinstance(default_branch, str):
        raise RecordError(f"{path}: defaultBranch is not a string")
    return HarnessConfig(
        state_dir=_state_dir(document, path),
        scripts_dir=_scripts_dir(document, path),
        default_branch=default_branch,
        phases=_phases(document),
        layers=_layers(document),
        typecheck_command=_command(document, path, "typecheck"),
        docs_root=_docs_root(document),
        project_name=_name(document.get("projectName")),
        reference_name=_reference_name(document),
        dev_server_command=_command(document, path, "devServer"),
        qa_port_seed=_qa_port_seed(document),
    )


def _state_dir(document: dict[str, object], path: Path) -> str:
    value = document.get("stateDir")
    if value is None:
        return DEFAULT_STATE_DIR
    if not isinstance(value, str):
        raise RecordError(f"{path}: stateDir is not a string")
    return value.rstrip("/") or DEFAULT_STATE_DIR


def _scripts_dir(document: dict[str, object], path: Path) -> str:
    value = document.get("scriptsDir")
    if value is None:
        return DEFAULT_SCRIPTS_DIR
    if not isinstance(value, str):
        raise RecordError(f"{path}: scriptsDir is not a string")
    return value.rstrip("/") or DEFAULT_SCRIPTS_DIR


def _command(document: dict[str, object], path: Path, key: str) -> str | None:
    commands = document.get("commands")
    value = commands.get(key) if isinstance(commands, dict) else None
    if value is None or isinstance(value, str):
        return value
    raise RecordError(f"{path}: commands.{key} is not a string")


def _qa_port_seed(document: dict[str, object]) -> int:
    qa = document.get("qa")
    value = qa.get("portSeed") if isinstance(qa, dict) else None
    # A JSON `true` decodes to a `bool`, which is an `int` subclass.
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    return DEFAULT_QA_PORT_SEED


def _docs_root(document: dict[str, object]) -> str | None:
    docs = document.get("docs")
    value = docs.get("root") if isinstance(docs, dict) else None
    if not isinstance(value, str):
        return None
    return value.rstrip("/") or None


def _reference_name(document: dict[str, object]) -> str | None:
    parity = document.get("parity")
    return _name(parity.get("referenceName")) if isinstance(parity, dict) else None


def _name(value: object) -> str | None:
    return value if isinstance(value, str) and value else None


def _phases(document: dict[str, object]) -> Mapping[str, bool | None]:
    # `hr_config_load` reads a `null` value as not set and a phase under a `phases` that is not an
    # object as `null`, and `hr_phase_enabled` reads not set as off; the schema defaults every
    # phase to off.
    value = document.get("phases")
    phases: dict[str, object] = value if isinstance(value, dict) else {}
    return MappingProxyType({phase: _phase(phases, phase) for phase in PHASES})


def _phase(phases: dict[str, object], phase: str) -> bool | None:
    value = phases.get(phase)
    if value is None:
        return False
    if isinstance(value, bool):
        return value
    return None


def _layers(document: dict[str, object]) -> tuple[LayerConfig, ...]:
    value = document.get("layers")
    if value is None:
        return ()
    if not isinstance(value, list):
        raise RecordError(f"{CONFIG_FILENAME}: layers is not an array")
    return tuple(_layer(entry, index) for index, entry in enumerate(value))


def _layer(entry: object, index: int) -> LayerConfig:
    if isinstance(entry, dict):
        name, path, conventions = (entry.get(key) for key in ("name", "path", "conventions"))
        if isinstance(name, str) and isinstance(path, str) and isinstance(conventions, str):
            return LayerConfig(name=name, path=path, conventions=conventions)
    raise RecordError(
        f"{CONFIG_FILENAME}: layers[{index}] is not a {{name, path, conventions}} object"
    )

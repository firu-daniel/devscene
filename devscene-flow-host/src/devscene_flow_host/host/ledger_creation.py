"""Renders the flow-progress ledger from its §1.3 template and writes it: once per branch for the
task engine, once per round for the user-review engine.

The rule:
- `LEDGER_TEMPLATE_FILES` maps an engine to its template file under `ledger_templates/` beside
  this module. Each file is the engine's block from
  `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, copied line for line,
  placeholders and parenthetical comments included, with one trailing newline. The file ships as
  package data, and `ledger_template` reads it through `importlib.resources` byte for byte, never by
  a repository path.
- `SEEDED_BY_PHASE` and `SEEDED_BY_REMOTE` are §1.3's *"Which switch reaches which entry"* items 1–4
  per engine: `phases.parity` reaches `A1.5g` and `A1.5f`, `phases.qa` reaches `P2` and `E`,
  `phases.docs` reaches `Dd`, and a remote-skipped `qa` reaches `E` only, never `P2`. In the
  user-review engine `phases.qa` reaches `RU` and `R4`, `phases.docs` reaches `R5d`, and a
  remote-skipped `qa` reaches `R4` only, never `RU`. `REMOTE_SKIPPABLE` is the phase ids the
  `- remote-skipped:` line may carry.
- `render_ledger` substitutes `<branch>`, every `records/config.py` → `PHASES` name's
  `<name>=<true|false>` by name, and the remote-skipped placeholder (`none` when empty, else the ids
  joined by `,`); inserts `GRAPH_HASH_PREFIX` + the digest as the line after `- remote-skipped:`;
  and rewrites `- [ ] <id>.` to `- [-] <id>.` for every id a `False` phase or a remote-skipped id
  reaches. A `None` phase is a `RecordError`: the ledger records only `true` or `false`, never a
  guess. A remote-skipped id outside `REMOTE_SKIPPABLE`, or a seeded id with no `- [ ] <id>.`
  line, is a `ValueError`; an engine with no template is a `LookupError`, raised by
  `ledger_template`. It fills the user-review header's `<n>` with `round_number`, whose absence is a
  `ValueError`, and puts the `screened` lines, as given, straight after the engine's screen entry
  (`host/screen_record.py` → `SCREEN_ENTRIES`), which stays `[ ]`.
- `create_ledger` writes a branch's ledger once, checked before it acts: an existing ledger returns
  `False` untouched, since a resume never rewrites one. Otherwise it renders, writes the ledger
  through `records/atomic_file.py` → `replace_file`, and returns `True`.
- `holds_active_round` is true only for a user-review ledger whose round is the active one
  (`records/review_rounds.py` → `active_review_round`). No ledger, a header that cannot be read and
  no review file are each `False`.
- `write_round_ledger` writes one ledger per user-review round, checked before it acts: a ledger
  that holds the active round returns `False` untouched. With no ledger it creates the active
  round's; a task run's ledger or an older round's it replaces, since that one's `[x]` marks would
  skip the new round's work. It writes as `create_ledger` does and returns `True`, carrying over the
  screened lines of the ledger it replaces and nothing else of it. No review file, an existing
  ledger whose header cannot be read, and a ledger of a round newer than the active one are each a
  `RecordError`, the file left as it is.

Deliberately not covered:
- The commit of the written ledger: `host/setup_functions.py` → `commit_ledger`'s.
- The docs engine's row.
- The screen entry's mark and its new record lines: `host/screen_record.py`'s.
- Reading the configuration and computing the digest: the caller passes both in.
"""

import functools
from collections.abc import Mapping, Sequence
from importlib.resources import files
from pathlib import Path
from types import MappingProxyType
from typing import Final

from devscene_flow_host.host.screen_record import SCREEN_ENTRIES
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.config import CONFIG_FILENAME, PHASES
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import (
    GRAPH_HASH_PREFIX,
    NO_REMOTE_SKIP,
    OPEN_MARK,
    REMOTE_SKIPPED_PREFIX,
    SKIPPED_MARK,
    TASK_ENGINE,
    USER_REVIEW_ENGINE,
    ledger_path,
    read_ledger_header,
    read_screened_lines,
)
from devscene_flow_host.records.review_rounds import active_review_round

LEDGER_TEMPLATE_DIRECTORY: Final = "ledger_templates"
LEDGER_TEMPLATE_FILES: Final[Mapping[str, str]] = MappingProxyType(
    {TASK_ENGINE: "task.md", USER_REVIEW_ENGINE: "user_review.md"}
)
SEEDED_BY_PHASE: Final[Mapping[str, Mapping[str, tuple[str, ...]]]] = MappingProxyType(
    {
        TASK_ENGINE: MappingProxyType(
            {"parity": ("A1.5g", "A1.5f"), "qa": ("P2", "E"), "docs": ("Dd",)}
        ),
        USER_REVIEW_ENGINE: MappingProxyType({"qa": ("RU", "R4"), "docs": ("R5d",)}),
    }
)
SEEDED_BY_REMOTE: Final[Mapping[str, Mapping[str, tuple[str, ...]]]] = MappingProxyType(
    {
        TASK_ENGINE: MappingProxyType({"qa": ("E",)}),
        USER_REVIEW_ENGINE: MappingProxyType({"qa": ("R4",)}),
    }
)
REMOTE_SKIPPABLE: Final = ("qa",)

_BRANCH_PLACEHOLDER: Final = "<branch>"
_ROUND_PLACEHOLDER: Final = "<n>"
_PHASE_PLACEHOLDER: Final = "<true|false>"
_REMOTE_PLACEHOLDER: Final = (
    "<phase ids this run's execution environment cannot run — today only `qa` — comma-separated,"
    " or `none`>"
)


@functools.cache
def ledger_template(engine: str) -> str:
    if engine not in LEDGER_TEMPLATE_FILES:
        raise LookupError(f"no ledger template for engine '{engine}'")
    resource = (
        files("devscene_flow_host.host") / LEDGER_TEMPLATE_DIRECTORY / LEDGER_TEMPLATE_FILES[engine]
    )
    return resource.read_bytes().decode("utf-8")


def render_ledger(
    engine: str,
    branch: str,
    *,
    phases: Mapping[str, bool | None],
    remote_skipped: Sequence[str],
    digest: str,
    round_number: int | None = None,
    screened: Sequence[str] = (),
) -> str:
    template = ledger_template(engine)
    if engine == USER_REVIEW_ENGINE and round_number is None:
        raise ValueError(f"a {USER_REVIEW_ENGINE} ledger needs a round number")
    for phase_id in remote_skipped:
        if phase_id not in REMOTE_SKIPPABLE:
            raise ValueError(
                f"remote-skipped id '{phase_id}' is not one of {', '.join(REMOTE_SKIPPABLE)}"
            )
    values: dict[str, bool] = {}
    for name in PHASES:
        value = phases.get(name)
        if value is None:
            raise RecordError(
                f"{CONFIG_FILENAME}: phases.{name} is unresolvable;"
                " the ledger records only true or false"
            )
        values[name] = value

    seeded: list[str] = []
    for name, entries in SEEDED_BY_PHASE[engine].items():
        if not values.get(name, True):
            seeded.extend(entries)
    for phase_id in remote_skipped:
        seeded.extend(SEEDED_BY_REMOTE[engine].get(phase_id, ()))

    text = template
    for name, value in values.items():
        text = text.replace(f"{name}={_PHASE_PLACEHOLDER}", f"{name}={str(value).lower()}")
    text = text.replace(
        _REMOTE_PLACEHOLDER, ",".join(remote_skipped) if remote_skipped else NO_REMOTE_SKIP
    )

    lines = text.split("\n")
    if round_number is not None:
        lines[0] = lines[0].replace(_ROUND_PLACEHOLDER, str(round_number))
    lines[0] = lines[0].replace(_BRANCH_PLACEHOLDER, branch)
    for entry in dict.fromkeys(seeded):
        open_prefix = f"{OPEN_MARK}{entry}."
        index = next((i for i, line in enumerate(lines) if line.startswith(open_prefix)), None)
        if index is None:
            raise ValueError(f"the {engine} ledger template has no '{open_prefix}' line to seed")
        lines[index] = SKIPPED_MARK + lines[index][len(OPEN_MARK) :]
    remote_index = next(i for i, line in enumerate(lines) if line.startswith(REMOTE_SKIPPED_PREFIX))
    lines.insert(remote_index + 1, GRAPH_HASH_PREFIX + digest)
    if screened:
        screen_prefix = f"{OPEN_MARK}{SCREEN_ENTRIES[engine][0]}."
        screen_index = next(i for i, line in enumerate(lines) if line.startswith(screen_prefix))
        lines[screen_index + 1 : screen_index + 1] = screened
    return "\n".join(lines)


def create_ledger(
    repo_root: Path,
    state_dir: str,
    branch: str,
    engine: str,
    *,
    phases: Mapping[str, bool | None],
    remote_skipped: Sequence[str],
    digest: str,
) -> bool:
    path = ledger_path(repo_root, state_dir, branch)
    if path.exists():
        return False
    text = render_ledger(
        engine, branch, phases=phases, remote_skipped=remote_skipped, digest=digest
    )
    replace_file(path, text.encode("utf-8"))
    return True


def holds_active_round(repo_root: Path, state_dir: str, branch: str) -> bool:
    active = active_review_round(repo_root, state_dir, branch)
    if active is None:
        return False
    try:
        header = read_ledger_header(repo_root, state_dir, branch)
    except RecordError:
        return False
    return (
        header is not None and header.engine == USER_REVIEW_ENGINE and header.round_number == active
    )


def write_round_ledger(
    repo_root: Path,
    state_dir: str,
    branch: str,
    *,
    phases: Mapping[str, bool | None],
    remote_skipped: Sequence[str],
    digest: str,
) -> bool:
    if holds_active_round(repo_root, state_dir, branch):
        return False
    active = active_review_round(repo_root, state_dir, branch)
    if active is None:
        raise RecordError(f"no user-review file exists for branch '{branch}'")
    path = ledger_path(repo_root, state_dir, branch)
    screened: tuple[str, ...] = ()
    if path.exists():
        header = read_ledger_header(repo_root, state_dir, branch)
        if header is None:
            raise RecordError(f"{path}: the first line is not a flow-progress header")
        if header.round_number is not None and header.round_number > active:
            raise RecordError(
                f"{path}: the ledger's round {header.round_number} is newer than the newest"
                f" user-review file's, round {active}"
            )
        screened = read_screened_lines(repo_root, state_dir, branch)
    text = render_ledger(
        USER_REVIEW_ENGINE,
        branch,
        phases=phases,
        remote_skipped=remote_skipped,
        digest=digest,
        round_number=active,
        screened=screened,
    )
    replace_file(path, text.encode("utf-8"))
    return True

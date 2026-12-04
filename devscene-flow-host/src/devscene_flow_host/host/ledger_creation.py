"""Renders the flow-progress ledger from its §1.3 template and writes it once per branch.

The rule:
- `LEDGER_TEMPLATES` maps an engine to its template, copied line for line from
  `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, placeholders and
  parenthetical comments included, lines joined by `\\n` with one trailing `\\n`. Only the task
  engine has a row.
- `SEEDED_BY_PHASE` and `SEEDED_BY_REMOTE` are §1.3's *"Which switch reaches which entry"* items 1–3
  per engine: `phases.parity` reaches `A1.5g` and `A1.5f`, `phases.qa` reaches `P2` and `E`, and a
  remote-skipped `qa` reaches `E` only, never `P2`. `REMOTE_SKIPPABLE` is the phase ids the
  `- remote-skipped:` line may carry.
- `render_ledger` substitutes `<branch>`, every `records/config.py` → `PHASES` name's
  `<name>=<true|false>` by name, and the remote-skipped placeholder (`none` when empty, else the ids
  joined by `,`); inserts `GRAPH_HASH_PREFIX` + the digest as the line after `- remote-skipped:`;
  and rewrites `- [ ] <id>.` to `- [-] <id>.` for every id a `False` phase or a remote-skipped id
  reaches. A `None` phase is a `RecordError`: the ledger records only `true` or `false`, never a
  guess. A remote-skipped id outside `REMOTE_SKIPPABLE`, or a seeded id with no `- [ ] <id>.`
  line, is a `ValueError`; an engine with no template is a `LookupError`.
- `create_ledger` is §1.4's creation, checked before it acts: an existing ledger returns `False`
  untouched, since a resume never rewrites one. Otherwise it renders, creates the `flow_progress`
  directory if absent, writes the ledger atomically with mode `0o644` through a `.progress.`
  temporary file in that directory and `os.replace`, and returns `True`.

Deliberately not covered:
- The commit of the written ledger: `host/setup_functions.py` → `commit_ledger`'s.
- The user-review and docs engines' rows.
- The screen's `P0` mark and its record lines: `host/screen_record.py`'s.
- Reading the configuration and computing the digest: the caller passes both in.
"""

import contextlib
import os
import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path
from types import MappingProxyType
from typing import Final

from devscene_flow_host.records.config import CONFIG_FILENAME, PHASES
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import (
    GRAPH_HASH_PREFIX,
    OPEN_MARK,
    SKIPPED_MARK,
    ledger_path,
)

_TASK_TEMPLATE: Final = "\n".join(
    (
        "# Flow progress — <branch>   (engine: task)",
        "",
        "## Run mode",
        "- phases: parity=<true|false>, qa=<true|false>, docs=<true|false>"
        "   (from devscene.config.json, read at this write; an unset flag is false)",
        "- remote-skipped: <phase ids this run's execution environment cannot run — today only"
        " `qa` — comma-separated, or `none`>"
        "   (from the launch prompt's remote-job clause, read at this write;"
        " `none` for a local run)",
        "",
        "## Planning",
        "- [ ] P0. Untrusted input screened (prompt-injection-reviewer SAFE)",
        "- [ ] P1. Task plan converged"
        " (business_parity + architecture + task-plan-reviewer all PASS)",
        "- [ ] P2. UI-test plan converged (ui-tests-plan-reviewer PASS) — or no_ui",
        "- [ ] P3. Plans committed & pushed (story index + per-task dir + UI-test plan)",
        "",
        "## Implementation",
        "- [ ] A.      Tasks implemented (story-index readiness all [x])",
        "- [ ] A1.5g.  Branch parity review resolved"
        " (index committed — or PASS with no findings, no file written)",
        "- [ ] A1.5f.  Parity findings fixed"
        " (findings index all [x] — or no index, the review having passed clean)",
        "- [ ] A2g.    Branch architecture review resolved"
        " (index committed — or PASS with no findings, no file written)",
        "- [ ] A2f.    Architecture findings fixed"
        " (findings index all [x] — or no index, the review having passed clean)",
        "- [ ] Bg.     Branch review generated & committed",
        "- [ ] Bm.     Review-plan meta-review PASS (B.2)",
        "- [ ] C.      Code-review findings fixed",
        "- [ ] C2g.    Skeptic review resolved"
        " (index committed — or PASS with no net-new findings, no file written)",
        "- [ ] C2m.    Skeptic meta-review PASS"
        " — or not owed (C2.1 returned PASS, so C2.2 never ran)",
        "- [ ] C2f.    Skeptic findings fixed"
        " (findings index all [x] — or no index, the review having passed clean)",
        "- [ ] E.      QA passed (UI-test index all [x], or only blocked tests left / no_ui)",
        "- [ ] G.      Run gates passed"
        " (the Run gates wrapper printed pass: test passed,"
        " typecheck passed or not run for <none>)",
        "- [ ] D.      Branch statistics committed & pushed",
        "",
    )
)

LEDGER_TEMPLATES: Final[Mapping[str, str]] = MappingProxyType({"task": _TASK_TEMPLATE})
SEEDED_BY_PHASE: Final[Mapping[str, Mapping[str, tuple[str, ...]]]] = MappingProxyType(
    {"task": MappingProxyType({"parity": ("A1.5g", "A1.5f"), "qa": ("P2", "E")})}
)
SEEDED_BY_REMOTE: Final[Mapping[str, Mapping[str, tuple[str, ...]]]] = MappingProxyType(
    {"task": MappingProxyType({"qa": ("E",)})}
)
REMOTE_SKIPPABLE: Final = ("qa",)

_BRANCH_PLACEHOLDER: Final = "<branch>"
_PHASE_PLACEHOLDER: Final = "<true|false>"
_REMOTE_PLACEHOLDER: Final = (
    "<phase ids this run's execution environment cannot run — today only `qa` — comma-separated,"
    " or `none`>"
)
_REMOTE_LINE_PREFIX: Final = "- remote-skipped:"
_NO_REMOTE_SKIP: Final = "none"
_LEDGER_MODE: Final = 0o644


def render_ledger(
    engine: str,
    branch: str,
    *,
    phases: Mapping[str, bool | None],
    remote_skipped: Sequence[str],
    digest: str,
) -> str:
    if engine not in LEDGER_TEMPLATES:
        raise LookupError(f"no ledger template for engine '{engine}'")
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

    text = LEDGER_TEMPLATES[engine]
    for name, value in values.items():
        text = text.replace(f"{name}={_PHASE_PLACEHOLDER}", f"{name}={str(value).lower()}")
    text = text.replace(
        _REMOTE_PLACEHOLDER, ",".join(remote_skipped) if remote_skipped else _NO_REMOTE_SKIP
    )

    lines = text.split("\n")
    lines[0] = lines[0].replace(_BRANCH_PLACEHOLDER, branch)
    for entry in dict.fromkeys(seeded):
        open_prefix = f"{OPEN_MARK}{entry}."
        index = next((i for i, line in enumerate(lines) if line.startswith(open_prefix)), None)
        if index is None:
            raise ValueError(f"the {engine} ledger template has no '{open_prefix}' line to seed")
        lines[index] = SKIPPED_MARK + lines[index][len(OPEN_MARK) :]
    remote_index = next(i for i, line in enumerate(lines) if line.startswith(_REMOTE_LINE_PREFIX))
    lines.insert(remote_index + 1, GRAPH_HASH_PREFIX + digest)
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
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".progress.")
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(text.encode("utf-8"))
        os.chmod(temporary, _LEDGER_MODE)
        os.replace(temporary, path)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary)
        raise
    return True

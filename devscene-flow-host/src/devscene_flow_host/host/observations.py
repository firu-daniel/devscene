"""The planning driver's improvement observations: collected during a drive, flushed into
`<state_dir>/improvement_observations/<branch>.md` with every machine path rewritten, and committed
as the `observations` artifact.

The rule:
- `Observations.add` is `prl_observe` (`cli/templates/scripts/lib/planning-record-lib.sh`, read in
  its history before the bash driver's retirement): the category must be one of `CATEGORIES`, each
  text is flattened to one line (`\\r` and `\\n` become spaces), an empty problem is refused, and
  the block `## <problem>` / `- **category:**` / `- **evidence:**` / `- **cost this run:**` is held
  in memory.
- `Observations.flush` is `prl_observe_flush`: best-effort, every failure one `observations: `
  log line and never an exception. With no blocks it does nothing. The existing file is kept up
  to its last non-blank line, less that line when it is exactly `CLOSING_LABEL`, less trailing
  blank lines, then a blank line; then `# Script-driven planning — <UTC ts>`, a blank line, the
  blocks and `CLOSING_LABEL`. The file is replaced atomically with mode `0o644`.
- The whole text passes through `host/machine_paths.py` → `rewrite_machine_paths` before it is
  written, so a machine path never stops the commit.
- When the commit raises, the previous file is restored — removed when there was none.

Deliberately not covered:
- How a machine path is rewritten: `host/machine_paths.py`.
- Which events are observed: the driver's, which calls `Observations.add`.
- Pushing: the wrapper's `--push`, which `commit_artifact` passes.
"""

import contextlib
import os
import tempfile
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from devscene_flow_host.host.commit_points import CommitPointError, commit_artifact
from devscene_flow_host.host.machine_paths import machine_needles, rewrite_machine_paths

CATEGORIES: Final = (
    "tooling-gap",
    "silent-failure",
    "flow-efficiency",
    "optimization",
    "agent-contract",
    "shared-state",
    "convention",
)
CLOSING_LABEL: Final = "# Task run (Phase D)"
OBSERVATIONS_DIRECTORY: Final = "improvement_observations"
OBSERVATIONS_ARTIFACT: Final = "observations"
SECTION_HEADING: Final = "# Script-driven planning — "
_TIMESTAMP_FORMAT: Final = "%Y-%m-%dT%H:%M:%SZ"
_BLANK_CHARACTERS: Final = " \t\r"
_FILE_MODE: Final = 0o644


def observations_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    return repo_root / state_dir / OBSERVATIONS_DIRECTORY / f"{branch}.md"


def one_line(text: str) -> str:
    return text.replace("\r", " ").replace("\n", " ")


class Observations:
    def __init__(self) -> None:
        self._blocks: list[str] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        if category not in CATEGORIES:
            raise ValueError(f"'{category}' is not an observation category")
        problem = one_line(problem)
        if not problem:
            raise ValueError("an observation needs a problem statement")
        self._blocks.append(
            f"## {problem}\n"
            f"- **category:** {category}\n"
            f"- **evidence:** {one_line(evidence)}\n"
            f"- **cost this run:** {one_line(cost)}\n\n"
        )

    async def flush(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        wrapper: Path,
        home: str | None,
        now: datetime,
        log: Callable[[str], None],
    ) -> None:
        if not self._blocks:
            return
        blocks = "".join(self._blocks)
        self._blocks.clear()
        rel = f"{state_dir}/{OBSERVATIONS_DIRECTORY}/{branch}.md"
        try:
            await _flush(
                blocks,
                path=observations_path(repo_root, state_dir, branch),
                rel=rel,
                repo_root=repo_root,
                main_repo=main_repo,
                wrapper=wrapper,
                home=home,
                now=now,
                log=log,
            )
        except Exception as error:
            log(f"observations: '{rel}' not flushed: {type(error).__name__}: {error}")


async def _flush(
    blocks: str,
    *,
    path: Path,
    rel: str,
    repo_root: Path,
    main_repo: Path,
    wrapper: Path,
    home: str | None,
    now: datetime,
    log: Callable[[str], None],
) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        log(f"observations: cannot write in '{Path(rel).parent.as_posix()}'; not flushed")
        return
    previous: bytes | None
    try:
        previous = path.read_bytes()
    except FileNotFoundError:
        previous = None
    except OSError:
        log(f"observations: cannot back up '{rel}'; not flushed")
        return
    stamp = (now.astimezone(UTC) if now.tzinfo is not None else now).strftime(_TIMESTAMP_FORMAT)
    kept = "" if previous is None else _kept(previous.decode("utf-8", errors="surrogateescape"))
    text = f"{kept}{SECTION_HEADING}{stamp}\n\n{blocks}{CLOSING_LABEL}\n"
    needles = machine_needles(worktree=str(repo_root), main_repo=str(main_repo), home=home, log=log)
    rewritten = rewrite_machine_paths(text, needles)
    try:
        _replace(path, rewritten.encode("utf-8", errors="surrogateescape"))
    except OSError:
        log(f"observations: cannot write '{rel}'; not flushed")
        return
    try:
        await commit_artifact(wrapper, repo_root, OBSERVATIONS_ARTIFACT)
    except (CommitPointError, OSError) as error:
        log(f"observations: the commit of '{rel}' failed: {error}")
        _restore(path, previous, rel, log)


def _is_blank(line: str) -> bool:
    return not line.strip(_BLANK_CHARACTERS)


def _kept(text: str) -> str:
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    last = len(lines)
    while last > 0 and _is_blank(lines[last - 1]):
        last -= 1
    if last > 0 and lines[last - 1] == CLOSING_LABEL:
        last -= 1
    while last > 0 and _is_blank(lines[last - 1]):
        last -= 1
    if last == 0:
        return ""
    return "".join(line + "\n" for line in lines[:last]) + "\n"


def _replace(path: Path, data: bytes) -> None:
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".observations.")
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
        os.chmod(temporary, _FILE_MODE)
        os.replace(temporary, path)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary)
        raise


def _restore(path: Path, previous: bytes | None, rel: str, log: Callable[[str], None]) -> None:
    try:
        if previous is None:
            path.unlink(missing_ok=True)
        else:
            _replace(path, previous)
    except OSError:
        log(f"observations: cannot restore '{rel}'")

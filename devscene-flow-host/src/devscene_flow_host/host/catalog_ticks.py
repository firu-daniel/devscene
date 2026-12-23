"""Changes the box of a docs catalog checklist's entry, and opens again every tick no commit holds.

The rule:
- `with_box` changes the one box character on `entry.line` and keeps every other character, line
  endings included. A line that no longer holds an entry with `entry.digest` is a `ValueError`.
- `reopen_uncommitted_ticks` opens every entry ticked on disk that no entry ticked at `HEAD` vouches
  for, and returns their box lines as opened, without blanks around them, in checklist order. It
  writes once, through `replace_file`, and only when it opened one; every other edit stays.
- An entry ticked at `HEAD` vouches for at most one entry ticked on disk: first one with its digest,
  then one with its `key` whose digest no entry at `HEAD` has, ticked or open, which is an entry
  whose text was edited. Each pass goes in checklist order.
- With no checklist on disk, or none at `HEAD`, it does nothing and returns `()`.
- A checklist that is not UTF-8 text, on disk or at `HEAD`, is a `RecordError`.

Deliberately not covered:
- The commit of a tick, and reporting a missing checklist: the caller's.
- An entry whose slug or path was edited: it is another entry, so its tick is opened.
"""

from collections.abc import Callable
from pathlib import Path

from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import DOCS_CHECKLIST
from devscene_flow_host.records.docs_checklist import ChecklistEntry, checklist_entries
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text


def with_box(text: str, entry: ChecklistEntry, *, ticked: bool) -> str:
    if not any(
        found.line == entry.line and found.digest == entry.digest
        for found in checklist_entries(text)
    ):
        raise ValueError(f"line {entry.line + 1} no longer holds the checklist entry {entry.key}")
    lines = text.split("\n")
    line = lines[entry.line]
    # Only blanks and `- ` come before the box, so the line's first bracket is the box's.
    mark = line.index("[") + 1
    lines[entry.line] = f"{line[:mark]}{'x' if ticked else ' '}{line[mark + 1 :]}"
    return "\n".join(lines)


def reopen_uncommitted_ticks(repo_root: Path, state_dir: str, branch: str) -> tuple[str, ...]:
    rel = DOCS_CHECKLIST.format(state_dir=state_dir, branch=branch)
    path = repo_root / rel
    if not path.is_file():
        return ()
    committed = committed_text(repo_root, rel)
    if committed is None:
        return ()
    try:
        text = path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None
    uncommitted = _uncommitted_ticks(checklist_entries(text), checklist_entries(committed))
    if not uncommitted:
        return ()
    for entry in uncommitted:
        text = with_box(text, entry, ticked=False)
    replace_file(path, text.encode("utf-8"))
    lines = text.split("\n")
    return tuple(lines[entry.line].strip() for entry in uncommitted)


def _uncommitted_ticks(
    on_disk: tuple[ChecklistEntry, ...], at_head: tuple[ChecklistEntry, ...]
) -> list[ChecklistEntry]:
    head_digests = {entry.digest for entry in at_head}
    vouchers = [entry for entry in at_head if entry.ticked]
    ticked = [entry for entry in on_disk if entry.ticked]
    left = _not_vouched_for(ticked, vouchers, lambda tick, entry: tick.digest == entry.digest)
    return _not_vouched_for(
        left,
        vouchers,
        lambda tick, entry: tick.key == entry.key and entry.digest not in head_digests,
    )


def _not_vouched_for(
    ticked: list[ChecklistEntry],
    vouchers: list[ChecklistEntry],
    vouches: Callable[[ChecklistEntry, ChecklistEntry], bool],
) -> list[ChecklistEntry]:
    """Takes each voucher it uses out of `vouchers`."""
    left: list[ChecklistEntry] = []
    for entry in ticked:
        voucher = next((tick for tick in vouchers if vouches(tick, entry)), None)
        if voucher is None:
            left.append(entry)
        else:
            vouchers.remove(voucher)
    return left

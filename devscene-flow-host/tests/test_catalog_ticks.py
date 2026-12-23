"""The rule this file exists to enforce: `with_box` changes one entry's box and no other byte, and
refuses a line that no longer holds that entry; `reopen_uncommitted_ticks` opens every entry ticked
on disk that no entry ticked at `HEAD` vouches for, by digest first and then by the key of an edited
entry, keeps every other edit, returns the box lines it opened, and writes nothing when it opened
none or when the checklist is missing on disk or at `HEAD`.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- A write that fails half-way: `replace_file`'s own.
"""

import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.catalog_ticks import reopen_uncommitted_ticks, with_box
from devscene_flow_host.records.docs_checklist import checklist_entries
from devscene_flow_host.records.errors import RecordError
from round_fixtures import commit, git

_REL: Final = "state/docs_catalog/feat_x_docs.md"
_HEADING: Final = "# Docs\n\n"
_PANEL_LINE: Final = "- [ ] `panel` · feature · docs/panel.md"
_STATE_LINE: Final = "- [ ] `state` · concept · docs/state.md"
_PANEL: Final = f"{_PANEL_LINE}\n  title: Panel\n  entry: screen: search\n"
_STATE: Final = f"{_STATE_LINE}\n  title: State\n  entry: stores: app\n"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _ticked(entry: str) -> str:
    return entry.replace("- [ ] ", "- [x] ", 1)


def _plant(root: Path, *, head: str | bytes, disk: str | bytes) -> Path:
    git(root, "init", "-q", "-b", "feat_x")
    path = root / _REL
    path.parent.mkdir(parents=True)
    path.write_bytes(_bytes(head))
    commit(root, [path], "one")
    path.write_bytes(_bytes(disk))
    return path


def _bytes(text: str | bytes) -> bytes:
    return text if isinstance(text, bytes) else text.encode("utf-8")


def _reopen(root: Path) -> tuple[str, ...]:
    return reopen_uncommitted_ticks(root, "state", "feat_x")


def _assert_untouched(root: Path, path: Path) -> None:
    before = (path.read_bytes(), path.stat().st_ino)
    assert _reopen(root) == ()
    # `replace_file` gives the path a new inode, so an unchanged one means no write.
    assert (path.read_bytes(), path.stat().st_ino) == before


def test_a_box_is_ticked_and_opened_and_nothing_else_changes() -> None:
    text = f"{_HEADING}{_PANEL}{_STATE}"
    state = checklist_entries(text)[1]
    ticked = with_box(text, state, ticked=True)
    assert ticked == f"{_HEADING}{_PANEL}{_ticked(_STATE)}"
    assert with_box(ticked, state, ticked=True) == ticked
    assert with_box(ticked, state, ticked=False) == text


def test_a_box_change_keeps_the_indent_the_line_endings_and_a_box_in_the_text() -> None:
    text = (
        "a\r\n\t- [ ] `a` · feature · docs/a.md\r\n  title: [ ] A\n  entry: `- [ ] ` b\r\n\r\nend"
    )
    (entry,) = checklist_entries(text)
    assert with_box(text, entry, ticked=True) == (
        "a\r\n\t- [x] `a` · feature · docs/a.md\r\n  title: [ ] A\n  entry: `- [ ] ` b\r\n\r\nend"
    )


@pytest.mark.parametrize(
    "changed",
    [
        "",
        f"{_HEADING}{_PANEL}",
        f"\n{_HEADING}{_STATE}",
        f"{_HEADING}{_STATE.replace('stores: app', 'stores: user')}",
    ],
)
def test_a_line_that_no_longer_holds_the_entry_is_refused(changed: str) -> None:
    (entry,) = checklist_entries(f"{_HEADING}{_STATE}")
    with pytest.raises(ValueError) as caught:
        with_box(changed, entry, ticked=True)
    assert str(caught.value) == (
        "line 3 no longer holds the checklist entry ('state', 'docs/state.md')"
    )


def test_a_tick_a_killed_drive_left_is_opened_and_the_committed_one_kept(tmp_path: Path) -> None:
    head = f"{_HEADING}{_ticked(_PANEL)}{_STATE}"
    path = _plant(tmp_path, head=head, disk=f"{_HEADING}{_ticked(_PANEL)}{_ticked(_STATE)}")
    assert _reopen(tmp_path) == (_STATE_LINE,)
    assert path.read_bytes() == _bytes(head)


def test_every_uncommitted_tick_is_opened_in_checklist_order(tmp_path: Path) -> None:
    head = f"{_HEADING}{_PANEL}{_STATE}"
    path = _plant(tmp_path, head=head, disk=f"{_HEADING}{_ticked(_PANEL)}{_ticked(_STATE)}")
    assert _reopen(tmp_path) == (_PANEL_LINE, _STATE_LINE)
    assert path.read_bytes() == _bytes(head)


def test_an_edit_beside_an_opened_tick_is_kept(tmp_path: Path) -> None:
    edited = _PANEL.replace("screen: search", "screen: search/*")
    added = "- [ ] `new` · concept · docs/new.md\n  title: New\n  entry: a\n"
    path = _plant(
        tmp_path,
        head=f"{_HEADING}{_PANEL}{_STATE}",
        disk=f"# My docs\n\n{edited}{_ticked(_STATE)}{added}",
    )
    assert _reopen(tmp_path) == (_STATE_LINE,)
    assert path.read_bytes() == _bytes(f"# My docs\n\n{edited}{_STATE}{added}")


def test_committed_ticks_are_untouched_when_the_entries_move(tmp_path: Path) -> None:
    path = _plant(
        tmp_path,
        head=f"{_HEADING}{_ticked(_PANEL)}{_ticked(_STATE)}",
        disk=f"{_HEADING}{_ticked(_STATE)}{_ticked(_PANEL)}",
    )
    _assert_untouched(tmp_path, path)


@pytest.mark.parametrize(
    ("old", "new"), [("title: State", "title: The State"), ("stores: app", "stores: app, user")]
)
def test_a_committed_tick_survives_an_edit_to_the_title_or_the_entry(
    tmp_path: Path, old: str, new: str
) -> None:
    path = _plant(
        tmp_path,
        head=f"{_HEADING}{_PANEL}{_ticked(_STATE)}",
        disk=f"{_HEADING}{_PANEL}{_ticked(_STATE).replace(old, new)}",
    )
    _assert_untouched(tmp_path, path)


@pytest.mark.parametrize("head", [f"{_HEADING}{_PANEL}{_STATE}", f"{_HEADING}{_PANEL}"])
def test_an_edited_entry_open_or_absent_at_head_loses_its_tick(tmp_path: Path, head: str) -> None:
    edited = _STATE.replace("stores: app", "stores: app, user")
    path = _plant(tmp_path, head=head, disk=f"{_HEADING}{_PANEL}{_ticked(edited)}")
    assert _reopen(tmp_path) == (_STATE_LINE,)
    assert path.read_bytes() == _bytes(f"{_HEADING}{_PANEL}{edited}")


def test_a_committed_tick_does_not_vouch_for_the_open_entry_with_its_key(tmp_path: Path) -> None:
    other = _STATE.replace("stores: app", "stores: user")
    head = f"{_HEADING}{_ticked(_STATE)}{other}"
    path = _plant(tmp_path, head=head, disk=f"{_HEADING}{_ticked(_STATE)}{_ticked(other)}")
    assert _reopen(tmp_path) == (_STATE_LINE,)
    assert path.read_bytes() == _bytes(head)


def test_an_edited_entry_keeps_its_tick_beside_a_ticked_open_one_with_its_key(
    tmp_path: Path,
) -> None:
    other = _STATE.replace("stores: app", "stores: user")
    edited = _STATE.replace("title: State", "title: The State")
    path = _plant(
        tmp_path,
        head=f"{_HEADING}{other}{_ticked(_STATE)}",
        disk=f"{_HEADING}{_ticked(other)}{_ticked(edited)}",
    )
    assert _reopen(tmp_path) == (_STATE_LINE,)
    assert path.read_bytes() == _bytes(f"{_HEADING}{other}{_ticked(edited)}")


def test_a_tick_used_for_its_own_digest_does_not_vouch_for_an_edited_entry(tmp_path: Path) -> None:
    edited = _STATE.replace("title: State", "title: The State")
    path = _plant(
        tmp_path,
        head=f"{_HEADING}{_ticked(_STATE)}",
        disk=f"{_HEADING}{_ticked(edited)}{_ticked(_STATE)}",
    )
    assert _reopen(tmp_path) == (_STATE_LINE,)
    assert path.read_bytes() == _bytes(f"{_HEADING}{edited}{_ticked(_STATE)}")


def test_a_second_call_changes_nothing(tmp_path: Path) -> None:
    path = _plant(
        tmp_path, head=f"{_HEADING}{_PANEL}{_STATE}", disk=f"{_HEADING}{_PANEL}{_ticked(_STATE)}"
    )
    assert _reopen(tmp_path) == (_STATE_LINE,)
    _assert_untouched(tmp_path, path)


def test_of_equal_entries_only_as_many_stay_ticked_as_at_head(tmp_path: Path) -> None:
    path = _plant(
        tmp_path,
        head=f"{_HEADING}{_ticked(_STATE)}{_STATE}{_STATE}",
        disk=f"{_HEADING}{_ticked(_STATE) * 3}",
    )
    assert _reopen(tmp_path) == (_STATE_LINE, _STATE_LINE)
    assert path.read_bytes() == _bytes(f"{_HEADING}{_ticked(_STATE)}{_STATE}{_STATE}")


def test_a_crlf_checklist_keeps_its_line_endings(tmp_path: Path) -> None:
    head = f"{_HEADING}{_ticked(_PANEL)}{_STATE}".replace("\n", "\r\n")
    disk = f"{_HEADING}{_ticked(_PANEL)}{_ticked(_STATE)}".replace("\n", "\r\n")
    path = _plant(tmp_path, head=head, disk=disk)
    assert _reopen(tmp_path) == (_STATE_LINE,)
    assert path.read_bytes() == _bytes(head)


def test_with_no_checklist_on_disk_nothing_is_written(tmp_path: Path) -> None:
    path = _plant(tmp_path, head=_ticked(_STATE), disk="")
    path.unlink()
    assert _reopen(tmp_path) == ()
    assert not path.exists()


def test_with_no_checklist_at_head_every_tick_stays(tmp_path: Path) -> None:
    path = _plant(tmp_path, head="", disk=_ticked(_STATE))
    git(tmp_path, "rm", "-q", "--cached", _REL)
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "two")
    _assert_untouched(tmp_path, path)


@pytest.mark.parametrize(("head", "disk"), [(b"\xff\n", _STATE), (_STATE, b"\xff\n")])
def test_a_checklist_that_is_not_utf8_is_a_record_error(
    tmp_path: Path, head: str | bytes, disk: str | bytes
) -> None:
    path = _plant(tmp_path, head=head, disk=disk)
    with pytest.raises(RecordError) as caught:
        _reopen(tmp_path)
    assert str(caught.value) == f"{path}: not UTF-8 text"
    assert path.read_bytes() == _bytes(disk)

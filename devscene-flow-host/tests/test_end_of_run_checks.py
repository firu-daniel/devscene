"""The rule this file exists to enforce: `read_end_of_run_checks` returns the `endOfRunChecks`
entries of `devscene.config.json` in configured order, `()` for an absent, `null` or empty list, and
raises `RecordError` with one exact line for a value that is not an array, an entry without string
`name`, `check` and `fix`, and a `check` or `fix` that is absolute or has a `..` segment.

Every case plants its configuration under `tmp_path`; every expected value is written from the
rules in the task plan, never taken from the reader's output.

Deliberately not covered:
- The file-level failures beyond a missing file: `tests/test_config.py` owns them.
"""

import json
from pathlib import Path

import pytest

from devscene_flow_host.records.end_of_run_checks import EndOfRunCheck, read_end_of_run_checks
from devscene_flow_host.records.errors import RecordError

_GOOD = {"name": "good", "check": "scripts/check.sh", "fix": "scripts/fix.sh"}


def _plant(root: Path, document: dict[str, object]) -> Path:
    (root / "devscene.config.json").write_text(json.dumps(document), encoding="utf-8")
    return root


def _refusal(root: Path, value: object) -> str:
    _plant(root, {"endOfRunChecks": value})
    with pytest.raises(RecordError) as error:
        read_end_of_run_checks(root)
    return str(error.value)


@pytest.mark.parametrize("document", [{}, {"endOfRunChecks": None}, {"endOfRunChecks": []}])
def test_an_absent_null_or_empty_list_is_no_checks(
    tmp_path: Path, document: dict[str, object]
) -> None:
    assert read_end_of_run_checks(_plant(tmp_path, document)) == ()


def test_the_entries_are_read_in_configured_order_without_helpers(tmp_path: Path) -> None:
    root = _plant(
        tmp_path,
        {
            "endOfRunChecks": [
                {"name": "z", "check": "z/check.sh", "fix": "z/fix.sh", "helpers": ["z/lib.sh"]},
                {"name": "a", "check": "a..b/check.sh", "fix": "fix.sh"},
            ]
        },
    )
    assert read_end_of_run_checks(root) == (
        EndOfRunCheck(name="z", check="z/check.sh", fix="z/fix.sh"),
        EndOfRunCheck(name="a", check="a..b/check.sh", fix="fix.sh"),
    )


@pytest.mark.parametrize("value", [{}, "x", 3, False])
def test_a_value_that_is_not_an_array_is_a_record_error(tmp_path: Path, value: object) -> None:
    assert _refusal(tmp_path, value) == "devscene.config.json: endOfRunChecks is not an array"


@pytest.mark.parametrize(
    "entry",
    [
        "x",
        None,
        {"check": "c.sh", "fix": "f.sh"},
        {"name": "a", "fix": "f.sh"},
        {"name": "a", "check": "c.sh"},
        {"name": 3, "check": "c.sh", "fix": "f.sh"},
        {"name": "a", "check": ["c.sh"], "fix": "f.sh"},
        {"name": "a", "check": "c.sh", "fix": None},
    ],
)
def test_an_entry_without_its_three_strings_is_a_record_error(
    tmp_path: Path, entry: object
) -> None:
    assert (
        _refusal(tmp_path, [_GOOD, entry])
        == "devscene.config.json: endOfRunChecks[1] is not a {name, check, fix} object"
    )


@pytest.mark.parametrize("key", ["check", "fix"])
def test_an_absolute_script_is_a_record_error(tmp_path: Path, key: str) -> None:
    assert (
        _refusal(tmp_path, [_GOOD, {**_GOOD, key: "/bin/x.sh"}])
        == f"devscene.config.json: endOfRunChecks[1].{key} is an absolute path"
    )


@pytest.mark.parametrize("key", ["check", "fix"])
@pytest.mark.parametrize("script", ["..", "../x.sh", "scripts/../../x.sh", "scripts/.."])
def test_a_script_with_a_parent_segment_is_a_record_error(
    tmp_path: Path, key: str, script: str
) -> None:
    assert (
        _refusal(tmp_path, [{**_GOOD, key: script}])
        == f"devscene.config.json: endOfRunChecks[0].{key} has a '..' segment"
    )


def test_a_missing_file_is_a_record_error(tmp_path: Path) -> None:
    with pytest.raises(RecordError) as error:
        read_end_of_run_checks(tmp_path)
    assert str(error.value) == f"no devscene.config.json at {tmp_path}"

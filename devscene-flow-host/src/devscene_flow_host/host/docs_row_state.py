"""What a docs phase row holds in memory while an agent is out, as JSON values, for the terminal
record's `row_state`.

The rule: `docs_row_state` gives JSON values only, and `restored_docs_row` reads them back to equal
states, but for a range's `names`.
- A range's `names` are left out and read back as `()`: they only decide whether a survey is needed,
  which the graph's `check` node does before any agent goes out.
- A state that holds no range, docs root or target has `None` there, and no written document is an
  empty list.
- Any other set of keys and any value of another type is a `ValueError` worded `BAD_ROW_STATE`,
  naming the flow.

Deliberately not covered:
- Writing the record and reading it from disk: `host/terminal_record.py`'s.
- Whether the values fit together or are still current: a text is taken as it stands.
"""

from collections.abc import Mapping
from dataclasses import asdict, fields

from devscene_flow_host.host.docs_documents_dispatch import DocsDocumentsState
from devscene_flow_host.host.docs_survey_dispatch import DocsSurveyState
from devscene_flow_host.host.terminal_record import BAD_ROW_STATE
from devscene_flow_host.records.docs_targets import DocsTarget
from devscene_flow_host.records.survey_range import SurveyRange


def docs_row_state(survey: DocsSurveyState, documents: DocsDocumentsState) -> dict[str, object]:
    target = documents.target
    return {
        "survey": {"range": _range_values(survey.range), "docs_root": survey.docs_root},
        "documents": {
            "target": None if target is None else asdict(target),
            "range": _range_values(documents.range),
            "written": [asdict(each) for each in documents.written],
        },
    }


def restored_docs_row(
    flow: str, stored: Mapping[str, object]
) -> tuple[DocsSurveyState, DocsDocumentsState]:
    try:
        if set(stored) != {"survey", "documents"}:
            raise ValueError("its keys are not the row's")
        return _survey(stored["survey"]), _documents(stored["documents"])
    except ValueError as error:
        raise ValueError(BAD_ROW_STATE.format(flow=flow, cause=error)) from None


def _range_values(value: SurveyRange | None) -> dict[str, object] | None:
    if value is None:
        return None
    return {
        "surveyed": value.surveyed,
        "names_command": value.names_command,
        "diff_command": value.diff_command,
    }


def _survey(value: object) -> DocsSurveyState:
    item = _object(value, {"range", "docs_root"}, "survey")
    docs_root = item["docs_root"]
    return DocsSurveyState(
        range=_range(item["range"]),
        docs_root=None if docs_root is None else _string(docs_root, "docs_root"),
    )


def _documents(value: object) -> DocsDocumentsState:
    item = _object(value, {"target", "range", "written"}, "documents")
    target, written = item["target"], item["written"]
    if not isinstance(written, list):
        raise ValueError("written is not a list")
    return DocsDocumentsState(
        target=None if target is None else _target(target, "target"),
        range=_range(item["range"]),
        written=tuple(_target(each, "written document") for each in written),
    )


def _range(value: object) -> SurveyRange | None:
    if value is None:
        return None
    item = _object(value, {"surveyed", "names_command", "diff_command"}, "range")
    return SurveyRange(
        surveyed=_string(item["surveyed"], "surveyed"),
        names=(),
        names_command=_string(item["names_command"], "names_command"),
        diff_command=_string(item["diff_command"], "diff_command"),
    )


def _target(value: object, name: str) -> DocsTarget:
    item = _object(value, {each.name for each in fields(DocsTarget)}, name)
    return DocsTarget(**{key: _string(text, key) for key, text in item.items()})


def _object(value: object, keys: set[str], name: str) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError(f"the {name} is not an object")
    if set(value) != keys:
        raise ValueError(f"the {name}'s keys are not its own")
    return value


def _string(value: object, name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{name} is not a string")
    return value

"""The rule this file exists to enforce: what a docs phase row holds while an agent is out reads
back equal after a trip through JSON text, but for a range's `names`, which read back as `()`; and
any other set of keys, and any value of another type, is a `ValueError` naming the flow and the
cause.

Every expected value is a literal written from the rules.

Deliberately not covered: the file the values are kept in, which is `test_terminal_record.py`'s.
"""

import json
from typing import Final

import pytest

from devscene_flow_host.host.docs_documents_dispatch import DocsDocumentsState
from devscene_flow_host.host.docs_row_state import docs_row_state, restored_docs_row
from devscene_flow_host.host.docs_survey_dispatch import DocsSurveyState
from devscene_flow_host.records.docs_targets import DocsTarget
from devscene_flow_host.records.survey_range import SurveyRange

_FLOW: Final = "task_docs_survey"
_REFUSED: Final = "the terminal record's state of 'task_docs_survey' does not decode: "
_NAMES_COMMAND: Final = "git diff --name-only main...c0ffee -- ':(top,exclude)state/*feat_x*'"
_DIFF_COMMAND: Final = "git diff main...c0ffee -- ':(top,exclude)state/*feat_x*'"
_RANGE: Final = SurveyRange("c0ffee", ("src/a.py", "src/b.py"), _NAMES_COMMAND, _DIFF_COMMAND)
_RESTORED_RANGE: Final = SurveyRange("c0ffee", (), _NAMES_COMMAND, _DIFF_COMMAND)
_GUIDE: Final = DocsTarget(
    " ", "guide", "new", "docs/guide.md", "the command is new", "see src/a.py", ""
)
_SETUP: Final = DocsTarget("x", "setup", "update", "docs/setup.md", "a key moved", "", "")
_USAGE: Final = DocsTarget("x", "usage", "new", "docs/usage.md", "a new verb", "src/b.py", "")
_QUOTED: Final = DocsTarget(
    " ",
    "names",
    "update",
    "docs/names.md",
    'the "name" isn\'t `fixed`\nžluťoučký kůň — 名前',
    "",
    "",
)


def _stored() -> dict[str, object]:
    return {
        "survey": {"range": _range(), "docs_root": "docs"},
        "documents": {"target": _target(), "range": _range(), "written": []},
    }


def _range() -> dict[str, object]:
    return {
        "surveyed": "c0ffee",
        "names_command": _NAMES_COMMAND,
        "diff_command": _DIFF_COMMAND,
    }


def _target() -> dict[str, object]:
    return {
        "mark": " ",
        "slug": "guide",
        "action": "new",
        "path": "docs/guide.md",
        "reason": "the command is new",
        "hints": "see src/a.py",
        "cause": "",
    }


@pytest.mark.parametrize(
    ("survey", "documents", "restored"),
    [
        pytest.param(
            DocsSurveyState(_RANGE, "docs"),
            DocsDocumentsState(),
            (DocsSurveyState(_RESTORED_RANGE, "docs"), DocsDocumentsState()),
            id="a survey out, no target",
        ),
        pytest.param(
            DocsSurveyState(_RANGE, "docs"),
            DocsDocumentsState(_GUIDE, _RANGE, (_SETUP, _USAGE)),
            (
                DocsSurveyState(_RESTORED_RANGE, "docs"),
                DocsDocumentsState(_GUIDE, _RESTORED_RANGE, (_SETUP, _USAGE)),
            ),
            id="a document out, two written before it",
        ),
        pytest.param(
            DocsSurveyState(),
            DocsDocumentsState(_QUOTED, _RANGE),
            (DocsSurveyState(), DocsDocumentsState(_QUOTED, _RESTORED_RANGE)),
            id="quotes, non-ASCII text and no hints",
        ),
        pytest.param(
            DocsSurveyState(),
            DocsDocumentsState(),
            (DocsSurveyState(), DocsDocumentsState()),
            id="both empty",
        ),
    ],
)
def test_the_states_read_back_from_json_text(
    survey: DocsSurveyState,
    documents: DocsDocumentsState,
    restored: tuple[DocsSurveyState, DocsDocumentsState],
) -> None:
    text = json.dumps(docs_row_state(survey, documents))
    assert restored_docs_row(_FLOW, json.loads(text)) == restored


def test_the_stored_values_are_the_states_without_the_names() -> None:
    survey = DocsSurveyState(_RANGE, "docs")
    assert docs_row_state(survey, DocsDocumentsState(_GUIDE, _RANGE)) == _stored()


def test_empty_states_are_stored_as_nulls_and_an_empty_list() -> None:
    assert docs_row_state(DocsSurveyState(), DocsDocumentsState()) == {
        "survey": {"range": None, "docs_root": None},
        "documents": {"target": None, "range": None, "written": []},
    }


@pytest.mark.parametrize(
    ("changed", "cause"),
    [
        pytest.param({"survey": None}, "the survey is not an object", id="survey null"),
        pytest.param({"extra": 1}, "its keys are not the row's", id="unknown key"),
        pytest.param(
            {"survey": {"range": None}}, "the survey's keys are not its own", id="no docs root"
        ),
        pytest.param(
            {"survey": {"range": [], "docs_root": "docs"}},
            "the range is not an object",
            id="range a list",
        ),
        pytest.param(
            {"survey": {"range": {**_range(), "names": []}, "docs_root": "docs"}},
            "the range's keys are not its own",
            id="range with names",
        ),
        pytest.param(
            {"survey": {"range": {**_range(), "surveyed": None}, "docs_root": "docs"}},
            "surveyed is not a string",
            id="range with a null",
        ),
        pytest.param(
            {"survey": {"range": None, "docs_root": 1}},
            "docs_root is not a string",
            id="docs root a number",
        ),
        pytest.param(
            {"documents": {"target": None, "range": None, "written": None}},
            "written is not a list",
            id="written null",
        ),
        pytest.param(
            {"documents": {"target": {**_target(), "reason": 7}, "range": None, "written": []}},
            "reason is not a string",
            id="target with a number",
        ),
        pytest.param(
            {"documents": {"target": None, "range": None, "written": [{"slug": "guide"}]}},
            "the written document's keys are not its own",
            id="written document with missing keys",
        ),
    ],
)
def test_a_changed_state_is_refused_naming_the_flow(changed: dict[str, object], cause: str) -> None:
    with pytest.raises(ValueError) as caught:
        restored_docs_row(_FLOW, {**_stored(), **changed})
    assert str(caught.value) == _REFUSED + cause


def test_a_missing_key_is_refused_naming_the_flow() -> None:
    stored = _stored()
    del stored["documents"]
    with pytest.raises(ValueError) as caught:
        restored_docs_row(_FLOW, stored)
    assert str(caught.value) == _REFUSED + "its keys are not the row's"

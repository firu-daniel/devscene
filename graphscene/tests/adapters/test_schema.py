"""The rule this file exists to enforce: the shipped schema is a valid draft-7 schema, and the
ECMA-262 translator (`graphscene.adapters.schema._ecma_patterns`) translates every shipped schema
`pattern`, translates every `patternProperties` key alike, rewrites only `$` and `.` in the
constructs it supports, refuses a `pattern` or `patternProperties` key using a construct it does
not handle, naming its schema path, and copies instance data under `const`, `enum`, `default` and
`examples` unchanged; and that the schema's function-node branch admits a function node's full
shape and refuses an unknown key and an `atomicWithPredecessor` other than `true`, that an
ordinary edge refuses a key it does not declare, and that a format-6 graph is refused.

Each expected violation is hand-written from the one change made to `valid_generic.json`.
"""

import copy
import json
from importlib.resources import files
from pathlib import Path

import pytest
from jsonschema import Draft7Validator

from graphscene.adapters.schema import _ecma_patterns, schema_violations
from graphscene.model.errors import Violation

_FIXTURES = Path(__file__).parents[1] / "fixtures" / "flow_graph"


def _generic() -> dict[str, object]:
    loaded = json.loads((_FIXTURES / "valid_generic.json").read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return copy.deepcopy(loaded)


def _with_function_node() -> dict[str, object]:
    graph = _generic()
    vocabulary = graph["vocabulary"]
    nodes = graph["nodes"]
    assert isinstance(vocabulary, dict) and isinstance(nodes, dict)
    vocabulary["hooks"] = {"announce": {}}
    vocabulary["functions"] = {"save_draft": {}}
    nodes["draft"] = {
        "kind": "function",
        "function": "save_draft",
        "args": {"target": "article"},
        "heartbeat": "saving the draft",
        "skip": [{"when": "stage_disabled", "to": "review_round"}],
        "outcomes": {
            "done": {"to": "review_round"},
            "crashed": {"binding": "<halt>", "reason": "crash"},
        },
        "before": ["announce"],
        "after": ["announce"],
        "atomicWithPredecessor": True,
    }
    edit_check = nodes["edit_check"]
    assert isinstance(edit_check, dict)
    edit_check["atomicWithPredecessor"] = True
    return graph


def _draft(graph: dict[str, object]) -> dict[str, object]:
    nodes = graph["nodes"]
    assert isinstance(nodes, dict)
    draft = nodes["draft"]
    assert isinstance(draft, dict)
    return draft


def test_the_function_node_branch_admits_the_full_shape() -> None:
    assert schema_violations(_with_function_node()) == []


def test_the_function_node_branch_refuses_an_unknown_key() -> None:
    graph = _with_function_node()
    _draft(graph)["agent"] = "article-writer"
    assert schema_violations(graph) == [
        Violation("nodes.draft", "Additional properties are not allowed ('agent' was unexpected)")
    ]


def test_the_function_node_branch_refuses_an_atomic_flag_of_false() -> None:
    graph = _with_function_node()
    _draft(graph)["atomicWithPredecessor"] = False
    assert schema_violations(graph) == [
        Violation("nodes.draft.atomicWithPredecessor", "True was expected")
    ]


def test_an_ordinary_edge_refuses_an_undeclared_key() -> None:
    graph = _generic()
    outcomes = _draft(graph)["outcomes"]
    assert isinstance(outcomes, dict)
    outcomes["done"]["label"] = "drafted"
    assert schema_violations(graph) == [
        Violation(
            "nodes.draft.outcomes.done",
            "Additional properties are not allowed ('label' was unexpected)",
        )
    ]


def test_a_format_6_graph_is_refused() -> None:
    graph = _generic()
    graph["formatVersion"] = 6
    assert schema_violations(graph) == [Violation("formatVersion", "7 was expected")]


def test_the_shipped_schema_is_a_valid_draft_7_schema() -> None:
    resource = files("graphscene") / "schemas" / "flow-graph.schema.json"
    Draft7Validator.check_schema(json.loads(resource.read_text(encoding="utf-8")))


def _refusal(path: str, pattern: str, construct: str) -> str:
    return (
        f"{path}: schema pattern {pattern!r} uses {construct!r}, "
        "which _ecma_pattern does not translate to ECMA-262"
    )


def test_every_shipped_schema_pattern_is_translatable() -> None:
    resource = files("graphscene") / "schemas" / "flow-graph.schema.json"
    _ecma_patterns(json.loads(resource.read_text(encoding="utf-8")))


@pytest.mark.parametrize(
    ("pattern", "construct"),
    [
        ("^\\d+$", "\\d"),
        ("^\\w+$", "\\w"),
        ("^\\s$", "\\s"),
        ("\\bx", "\\b"),
        ("^\\p{L}$", "\\p"),
        ("(?<=a)b", "(?<"),
        ("(?i)abc", "(?i"),
        ("^[[:alpha:]]$", "["),
        ("^a{x$", "{"),
        ("^a{,3}$", "{"),
        ("^a}$", "}"),
        ("^a]$", "]"),
        ("^[]a]$", "[]"),
        ("^[^]a]$", "[^]"),
        ("a\\", "\\"),
    ],
)
def test_an_untranslatable_pattern_construct_is_refused(pattern: str, construct: str) -> None:
    with pytest.raises(ValueError) as raised:
        _ecma_patterns({"definitions": {"x": {"pattern": pattern}}})
    assert str(raised.value) == _refusal("definitions.x.pattern", pattern, construct)


def test_a_refusal_names_a_nested_schema_path() -> None:
    with pytest.raises(ValueError) as raised:
        _ecma_patterns({"anyOf": [{"properties": {"name": {"pattern": "\\d"}}}]})
    assert str(raised.value) == _refusal("anyOf[0].properties.name.pattern", "\\d", "\\d")


def test_a_property_named_pattern_is_recursed_as_a_subschema() -> None:
    with pytest.raises(ValueError) as raised:
        _ecma_patterns({"properties": {"pattern": {"pattern": "\\d"}}})
    assert str(raised.value) == _refusal("properties.pattern.pattern", "\\d", "\\d")


def test_a_pattern_properties_key_is_translated() -> None:
    assert _ecma_patterns({"patternProperties": {"^a$": {"type": "integer"}}}) == {
        "patternProperties": {"^a\\Z": {"type": "integer"}}
    }


def test_an_untranslatable_pattern_properties_key_is_refused() -> None:
    with pytest.raises(ValueError) as raised:
        _ecma_patterns({"patternProperties": {"^\\d$": {}}})
    assert str(raised.value) == _refusal("patternProperties.^\\d$", "^\\d$", "\\d")


def test_instance_data_under_a_data_keyword_is_copied_unchanged() -> None:
    schema = {"const": {"pattern": "a.b"}, "enum": [{"pattern": "\\d"}]}
    assert _ecma_patterns(schema) == {"const": {"pattern": "a.b"}, "enum": [{"pattern": "\\d"}]}


def test_supported_constructs_translate_unchanged_but_for_dollar_and_dot() -> None:
    dot = "[^\\n\\r\\u2028\\u2029]"
    cases = {
        "^\\{state_dir\\}/.+/$": f"^\\{{state_dir\\}}/{dot}+/\\Z",
        "^[A-Za-z0-9][A-Za-z0-9.]*$": "^[A-Za-z0-9][A-Za-z0-9.]*\\Z",
        "^(?:ab|c){2,3}$": "^(?:ab|c){2,3}\\Z",
        "^[^\\]a-z]?$": "^[^\\]a-z]?\\Z",
    }
    schema = {"definitions": {str(index): {"pattern": p} for index, p in enumerate(cases)}}
    assert _ecma_patterns(schema) == {
        "definitions": {
            str(index): {"pattern": translated} for index, translated in enumerate(cases.values())
        }
    }

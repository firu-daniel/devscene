"""The rule this file exists to enforce: a function node and its vocabulary declaration are
immutable plain types, the node naming itself by a class-level `kind` that is never a field, and
the optional `atomic_with_predecessor` and `Vocabulary.functions` default to `False` and `None`
(`graphscene.model.flow_graph`).
"""

import dataclasses
from types import MappingProxyType

import pytest

from graphscene.model.flow_graph import (
    DispatchNode,
    FunctionDeclaration,
    FunctionNode,
    RouteEdge,
    Vocabulary,
)

_EDGE = RouteEdge("review", None, None, None, None, None, None)
_FUNCTION_NODE = FunctionNode(
    id="land",
    function="merge",
    args=MappingProxyType({"target": "main"}),
    heartbeat=None,
    outcomes=MappingProxyType({"merged": _EDGE}),
    skip=None,
    before=None,
    after=None,
)
_DISPATCH_NODE = DispatchNode(
    id="draft",
    agent="writer",
    heartbeat="draft.heartbeat",
    outcomes=MappingProxyType({"written": _EDGE}),
    prompts=None,
    findings_folder=None,
    skip=None,
    prompt_source=None,
    before=None,
    after=None,
)
_VOCABULARY = Vocabulary(
    outcomes=MappingProxyType({}),
    bindings=MappingProxyType({}),
    predicates=MappingProxyType({}),
    hooks=None,
)


@pytest.mark.parametrize(
    ("instance", "field"),
    ((_FUNCTION_NODE, "function"), (FunctionDeclaration(), "name"), (_VOCABULARY, "functions")),
    ids=("FunctionNode", "FunctionDeclaration", "Vocabulary"),
)
def test_every_class_is_frozen(instance: object, field: str) -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(instance, field, "changed")


def test_the_function_node_kind_is_its_literal_and_a_class_attribute_not_a_field() -> None:
    assert FunctionNode.kind == "function"
    assert "kind" not in {f.name for f in dataclasses.fields(FunctionNode)}


def test_the_function_node_fields_are_in_their_declared_order() -> None:
    assert [f.name for f in dataclasses.fields(FunctionNode)] == [
        "id",
        "function",
        "args",
        "heartbeat",
        "outcomes",
        "skip",
        "before",
        "after",
        "atomic_with_predecessor",
    ]


def test_atomic_with_predecessor_defaults_to_false_on_both_node_kinds() -> None:
    assert _FUNCTION_NODE.atomic_with_predecessor is False
    assert _DISPATCH_NODE.atomic_with_predecessor is False


def test_vocabulary_functions_defaults_to_none() -> None:
    assert _VOCABULARY.functions is None

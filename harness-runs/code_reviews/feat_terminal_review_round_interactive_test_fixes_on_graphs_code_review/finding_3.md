### 3. No test holds the new graph to the canonical loop block it copies

**File:** `devscene-flow-host/tests/test_entry_loop_graph.py` (`test_the_shipped_user_review_fixes_graph_is_the_limited_variant`) — "path = _FLOWS / \"user_review_fixes.graph.json\""

GraphScene has no include, so every loop graph under `cli/templates/scripts/flows/` is a copy of the block that `devscene-flow-host/tests/entry_loop_graph.py` → `entry_loop_document` builds. `test_entry_loop_graph.py` compares the shipped copies with it. The branch ships `user_review_interactive_test_fixes.graph.json`, and `devscene-flow-host/README.md` → **The per-entry loop.** now states that it is "the same variant without `closes_row`", but no test compares the two.

The agreement checks cover parts of the graph, such as the review limit, the caps and the parks of its function nodes. They do not compare the whole graph with the block, so a later change to the block would be made in every compared graph and could miss this one with every suite passing.

A probe confirmed that the two are equal today: `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/loop_variant_probe.py` compared the shipped file with `entry_loop_document(review=True, already_passing_closes=False, limited=True)`, its `flow` and `description` taken over, and found them equal, key order included.

**Fix:** in `devscene-flow-host/tests/test_entry_loop_graph.py`, replace `test_the_shipped_user_review_fixes_graph_is_the_limited_variant` with one case per shipped graph:

```python
@pytest.mark.parametrize(
    ("flow", "closes_row"),
    [("user_review_fixes", True), ("user_review_interactive_test_fixes", False)],
)
def test_a_shipped_reviewed_fixes_graph_is_the_limited_variant(
    flow: str, closes_row: bool
) -> None:
    path = _FLOWS / f"{flow}.graph.json"
    shipped = json.loads(path.read_text(encoding="utf-8"))
    expected = entry_loop_document(
        review=True, already_passing_closes=False, closes_row=closes_row, limited=True
    )
    expected["flow"] = shipped["flow"]
    expected["description"] = shipped["description"]

    assert shipped["flow"] == flow
    assert shipped == expected
    assert json.dumps(shipped, ensure_ascii=False) == json.dumps(expected, ensure_ascii=False)
```

In the module docstring, change

```
`user_review_fixes.graph.json` is the `limited` variant with `review` and `closes_row`, the
`limited` variant without `closes_row` declares `check_review_limit` after `push_branch`, and
```

to

```
`user_review_fixes.graph.json` is the `limited` variant with `review` and `closes_row`, and
`user_review_interactive_test_fixes.graph.json` the same without `closes_row`; the
`limited` variant without `closes_row` declares `check_review_limit` after `push_branch`, and
```

**Deviations from plan:** the new test's signature is on one line, not wrapped as above: `ruff format` rejects the wrapped form.

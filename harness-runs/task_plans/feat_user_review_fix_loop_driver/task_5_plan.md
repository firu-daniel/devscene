### Task 5 — Give the per-entry loop a review limit step

**Goal:** Add the `check_review_limit` function to the per-entry loop, and the canonical graph variant that uses it.

**Depends on:** Task 4, which ships `cli/templates/scripts/flows/user_review_fixes.graph.json`. Its node `limit` runs `check_review_limit`: `within` goes to `implement`, `spent` escalates with reason `cap` and the summary `the layer's review limit is spent`, `error` is `<ask>` resuming at `limit`. `pick`'s `next`, `advance`'s `more_layers` and `review`'s `FAIL` all go to `limit`. The outcomes `within` and `spent` follow `PASS` and `FAIL`, and the function follows `flip_row_entry`.

The loop counts a layer's failed reviews in the walk's `iteration` counter, which starts at 0 on every drive. The new step asks for a count that outlives the drive. The graph's own counter stays as a second stop inside one drive.

**Where this task stops.** The count itself is Task 7's. This task takes it as a callable:

```python
review_limit: Callable[[ReadinessEntry, int], str | None] | None = None
```

It gets the open entry and the `layer` counter's value. It returns `None` while the limit has room, or a one-line detail once it is spent.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`
- `devscene-flow-host/tests/entry_loop_graph.py`
- `devscene-flow-host/tests/test_entry_loop.py`
- `devscene-flow-host/tests/test_entry_loop_graph.py`

**Work:**

- [ ] `entry_loop.py`: add the `Final`s `LIMIT_NODE = "limit"`, `CHECK_REVIEW_LIMIT = "check_review_limit"`, `WITHIN_OUTCOME = "within"` and `SPENT_OUTCOME = "spent"`, and the `FUNCTIONS` row `CHECK_REVIEW_LIMIT: WITHIN_OUTCOME`.
- [ ] `EntryLoopFunctions` takes `review_limit` as above. `check_review_limit` is `Completed("within")` on `None` and `Completed("spent", <detail>)` otherwise. With no callable it is `Failed("agent", "check_review_limit at '<node>': row <row> has no review limit")`. With no open entry it fails as `advance_layer` does, and a `RecordError` takes the same mapping as in the other functions.
- [ ] `entry_loop_graph.py`: a keyword `limited=False`, valid only with `review` and `closes_row`, each refused with a `ValueError` that says why. It builds the `limit` node and routes the three edges into it. With `limited=False` every document stays byte for byte what it is today.
- [ ] `test_entry_loop_graph.py`: the shipped `user_review_fixes.graph.json` equals the `limited` variant with its own `flow` and `description`. Walk cases with a planted `review_limit`: a spent limit at the first layer stops with reason `cap` and starts no agent; a limit spent after a failed review stops before the implementer runs again; a limit with room walks review, fix and commit for two layers.
- [ ] `test_entry_loop.py`: one case per result of `check_review_limit`, the missing callable included.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_entry_loop_graph.py` and the same for `tests/test_entry_loop.py` pass.
- The module docstrings of `entry_loop.py` and `entry_loop_graph.py` state the new function and variant under *"The rule:"*.
- No existing expected graph or outcome in either suite changed.

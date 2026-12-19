### Task 6 — Read `docs.root` and let the flow host tick the docs entry

**Goal:** Give the flow host the two small things the docs-survey row needs: the documentation root from the configuration, and the right to tick `Dd`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/config.py`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/entry_ticks.py`
- `devscene-flow-host/tests/test_config.py`
- `devscene-flow-host/tests/test_commit_points.py`

**Work:**

- [ ] `records/config.py`: add `docs_root: str | None = None` to `HarnessConfig`, read from `docs.root` with trailing `/` removed. An absent `docs`, a `docs` that is not an object, and a `root` that is not a string or is empty once stripped are each `None`, never a `RecordError`: every run reads this file, and a run with the docs phase off must behave as it does today. Say so in the module docstring, which counts and names the keys read.
- [ ] `host/commit_points.py`: add `DOCS_ENTRY` (already in `records/ledger.py`) to `_FLIPPABLE_ENTRIES` between `RUN_GATES_ENTRY` and `STATISTICS_ENTRY`, put `Dd` between `G` and `Ds` in `flip_ledger_entry`'s `ValueError` text, and name the docs entry in the docstring's list.
- [ ] `host/entry_ticks.py`: add `DOCS_ENTRY: "A docs-target-list commit could not be pushed"` to `PUSH_PROBLEMS`, and name the docs-survey step in the docstring's first line.
- [ ] Tests: in `test_config.py`, a set root, one with a trailing slash, and each `None` shape; in `test_commit_points.py`, `Dd` flipped from `[ ]` to `[x]`, and the three assertions that quote the `ValueError` text.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_config.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_commit_points.py` passes.

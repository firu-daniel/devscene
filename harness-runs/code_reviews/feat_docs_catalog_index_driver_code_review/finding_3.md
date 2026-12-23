### 3. Two modules still build the index's path themselves beside the now public `index_path`

**Files:**

- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py` (`DocsSurveyExecutor._section`) — "index = PurePosixPath(docs_root) / INDEX_FILENAME"
- `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py` — "(self._repo_root / docs_root / INDEX_FILENAME).is_file()"

This branch made `host/docs_target_edits.py` → `index_path` the public owner of where the documentation index lives, and the docstring of `host/catalog_index.py` says the index has "one path rule" there. Both sites above join `docs.root` with `INDEX_FILENAME` a second time, although both modules already import from `docs_target_edits`. The copies predate the branch and give the same path today, so behaviour is unchanged. `.claude/context/conventions.md` → `### Where a new responsibility goes` asks for the owner to be imported.

**Fix:** behaviour stays the same.

In `docs_survey_dispatch.py`, import `index_path` beside `with_taken_over`, drop `INDEX_FILENAME` from the `docs_target_list` import, and change the line in `_section`:

```python
from devscene_flow_host.host.docs_target_edits import index_path, with_taken_over
```

```python
        index = index_path(docs_root)
```

`PurePosixPath` stays imported there: other lines use it.

In `docs_next_target.py`, remove the line `from devscene_flow_host.host.docs_target_list import INDEX_FILENAME`, and change the other import and the test:

```python
from devscene_flow_host.host.docs_target_edits import (
    index_path,
    is_index_step,
    taken_over_slugs,
    with_index,
)
```

```python
        if self._state.written and (self._repo_root / index_path(docs_root)).is_file():
```

No test needs a change: `tests/test_docs_survey_dispatch.py` and `tests/test_docs_next_target.py` already cover both sites.

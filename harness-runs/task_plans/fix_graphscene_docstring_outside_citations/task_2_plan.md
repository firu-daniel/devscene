### Task 2 — Register the outside-citation test as a tree guard

**Goal:** A later unit that edits any GraphScene source or test file runs the outside-citation test, because `devscene.config.json` → `treeGuards` names it.

**Depends on:** Task 1, which creates `graphscene/tests/test_outside_citations.py`. That test reads every `.py` file under `graphscene/src/` and `graphscene/tests/` as text and fails when a docstring or comment cites a file outside the package. This task changes nothing in it.

### Targets

- `devscene.config.json` — two entries in `treeGuards`.

**Work:**

- [ ] After the last existing entry whose `covers` starts with `graphscene/`, add two entries in the existing form. Both have `"test": "tests/test_outside_citations.py"`, the path the `graphscene` layer's single-file test command takes, relative to `graphscene/`. Their `covers` values are `graphscene/src/graphscene/**` and `graphscene/tests/**`. Change no other entry.

**Verification:**

- `git diff devscene.config.json` shows only the two added entries, and the file is still valid JSON.
- Each `covers` glob matches files the test reads: `graphscene/src/graphscene/engine/safety.py` for the first, `graphscene/tests/facade/test_run_mode.py` for the second.

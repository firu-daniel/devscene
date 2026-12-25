### 3. With every box ticked, the run still parks over an edited `needs_review.md` or `parity_gaps.md` it will not touch

**File:** `devscene-flow-host/src/devscene_flow_host/host/users_changes.py` (`users_changes`) — "if rel == needs_review:"

`users_changes` judges the two registers whether or not an entry is open. Only `CatalogCommits.save` writes and commits them, and it runs only for an open entry. Once every box is ticked, the row only writes and commits the run summary. A user who notes something in `needs_review.md` after the last document, or before typing the command again to finish the run, is then stopped by a question that says the run "would put back or commit" that file, which is not so.

A probe over `run_catalog_row` with every box ticked and an edited `needs_review.md` showed it (`bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/branch_review_probe_2.py`): `users_changes` returned `('state/docs_catalog/needs_review.md',)`, and the outcome was `park`, raised by `next`.

**Fix:** look at the registers only while an entry's document is open. In `is_users`, before the two register tests, add:

```python
if rel in (needs_review, parity_gaps) and not documents:
    return False
```

`documents` is empty exactly when no open entry has a document the row would write, so no save can take the registers.

In the module docstring's first item, change "`needs_review.md`, `parity_gaps.md`," to "`needs_review.md` and `parity_gaps.md` while an entry is open,".

**Test:** in `devscene-flow-host/tests/test_users_changes.py`, add a case, parametrized over `_NEEDS_REVIEW` and `_GAPS`, with `_CHECKLIST` committed as `_ALL_TICKED` and the register committed and then edited. Assert `run.changes() == ()`, and that the edited text is still on disk.

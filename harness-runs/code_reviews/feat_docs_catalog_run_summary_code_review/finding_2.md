### 2. Word a register whose recorded lines are all gone without "none recorded"

**File:** `devscene-run-report/src/devscene_run_report/render/docs_catalog.py` → `_register` — `if fact.entries else "none recorded"`

When a run recorded lines in `needs_review.md` or `parity_gaps.md` and `HEAD`'s file no longer holds any of them, `RegisterEntries` has empty `entries` and a `gone` above 0. `_register` then starts with `none recorded` and appends the `gone` clause, so the section says:

```
- **Parity gaps:** none recorded; 1 more recorded and no longer in the file
```

The line contradicts itself: the run did record one. It also names no file, because the path is printed only when an entry is still held. The committed test `devscene-run-report/tests/test_docs_catalog_section.py` → `_ENTRIES_GONE` holds this exact text. The case arises when a person settles the entries and removes them from the register before the section is written, for example between two launches.

This was confirmed by reading `_register` and that test's literal, not by running them.

**Fix:** give the case its own form. In `_register`, replace the lines from `line = f"{len(fact.entries)} recorded` to `return one_line(line)` with:

```python
    if not fact.entries:
        if fact.gone > 0:
            return one_line(f"{fact.gone} recorded and no longer in {fact.path}")
        return "none recorded"
    line = f"{len(fact.entries)} recorded → {fact.path}"
    if fact.gone > 0:
        line += f"; {fact.gone} more recorded and no longer in the file"
    return one_line(line)
```

The forms with an entry still held, and with nothing recorded at all, stay as they are.

- [ ] In `devscene-run-report/tests/test_docs_catalog_section.py` → `_ENTRIES_GONE`, change the parity line to:

  ```
  - **Parity gaps:** 1 recorded and no longer in harness-runs/docs/parity_gaps.md
  ```

  The needs-review line of the same literal, which still holds one entry, does not change.
- [ ] Run that one file: `bash scripts/python-service.sh --package devscene-run-report test tests/test_docs_catalog_section.py`.

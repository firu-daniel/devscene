### Task 6 — Tick, skip and add entries in the target list's text

**Goal:** Add `host/docs_target_edits.py`, the pure functions that change the task section of a target list: tick an entry, skip it with a cause, add missed documents, add the index.

**Depends on:** Task 5: `records/docs_targets.py` → `DocsTarget(mark, slug, action, path, reason, hints, cause)` and `parse_docs_section(text, path) -> DocsSection | None`.

**Constraint.** The format is `plugin/instructions/docs_phase_instructions.md` → `## The target list`, which the engine session writes too. Every byte outside the changed entry stays as it was.

**Where this task stops.** No file is read or written. Tasks 10 and 11 read the list, call these functions and write the result.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_target_edits.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/docs_target_list.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py` (one import)
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_templates/cause.md` (new)
- `devscene-flow-host/tests/test_docs_target_edits.py` (new)

**Work:**

- [ ] `with_written(text, target) -> str` turns the entry's mark into `[x]`. `with_skipped(text, target, cause) -> str` turns it into `[-]` and sets its `  - cause:` line, after the entry's other lines, replacing one it already has; the cause is flattened to one line, and an empty one is a `ValueError`. Both work on an entry of any mark. An entry is found in the `## Survey — task` section by its slug and path together; none is a `ValueError`.
- [ ] `with_missed(text, missed, docs_root) -> str` over a sequence of `MissedDocument(slug, reporter, path)`, `path` being `None` when no single file bears the name. Each becomes an entry after the section's last one but before an entry for `<docs_root>/INDEX.md`: action `update`, reason `reported as missed by the review of <reporter>`, empty hints. With a path it is `[ ]`. With none it is `[-]` with the path `none` and the cause `no single document named <slug>`. A slug or a path the section already holds is not added again. The slug is text an agent returned, so `with_missed` never raises for one: it passes each through `missed_slug(value) -> str | None`, which flattens the value to one line and strips the white space and backticks around it, and leaves out a slug that is `None`. `missed_slug` is `None` for a value that is then empty, still holds a backtick or cannot be encoded as UTF-8. Task 11 calls it too, before it looks for the slug's file.
- [ ] `with_index(text, docs_root) -> str` adds a last `[ ]` entry: slug `index`, action `update`, path `<docs_root>/INDEX.md`, reason `INDEX_REASON`, the constant `documents written in this section`, and empty hints. `is_index_step(target, docs_root) -> bool` is true for that path with that reason, so an index entry the survey itself listed is still written and reviewed like any document.
- [ ] Build new entries with `docs_target_list.py`'s entry template and checks, widened to a skipped entry with the path `none`. Move `INDEX_FILENAME` there from `docs_survey_dispatch.py`, which imports it.
- [ ] `test_docs_target_edits.py`: each function over a literal list, compared whole; a second section after the task's, untouched; `\r\n` and bytes outside the section kept; a slug given twice with two paths; a missed slug in backticks and white space, added without them; one that is only backticks, one with a backtick inside and one that is not encodable, each left out with the other missed slugs still added; a missed slug already held, a missed path already held, and the order before INDEX. Every result parses through `parse_docs_section`.

**Deviations from plan:**

- **Assumption:** a slug and path the section lists twice are changed in both places, so a later step does not find the second one open again; reversible, in `_matching`'s callers alone.
- **Assumption:** `with_index` adds nothing when any entry already has the index's path, which makes applying it twice safe; reversible, one condition.
- Not changed, outside this task's targets: `records/docs_targets.py` → `_entries` raises a raw `ValueError` (`zip() argument 2 is longer than argument 1`), not a `RecordError`, for `- result: targets` with no entry. The format has no such section and the strict `zip` predates this branch. The edits raise the same `ValueError` there.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_target_edits.py` passes.
- Applying one edit twice gives the same text as applying it once.

### Task 5 — Read each target of the list and the range its documents cover

**Goal:** Let the flow host read the target list entry by entry, and build the diff commands for the commit a list was surveyed at.

**Why.** The existing reader returns counts for the run summary. The driver needs each entry's fields, and the documents must be written from the range the survey covered, not from a `HEAD` that already holds document commits.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/docs_targets.py`
- `devscene-flow-host/src/devscene_flow_host/records/survey_range.py`
- `devscene-flow-host/tests/test_docs_targets.py`
- `devscene-flow-host/tests/test_survey_range.py`

**Work:**

- [ ] `docs_targets.py`: add two frozen dataclasses and one function.
  - `DocsTarget(mark, slug, action, path, reason, hints, cause)`, all `str`; a line the entry lacks is `""`.
  - `DocsSection(surveyed, follows_another, targets)`: `surveyed` is the text of the section's `- surveyed:` line, `""` when absent; `follows_another` is true when another `## Survey — ` heading stands before the task section; `targets` is a tuple of `DocsTarget` in the list's order.
  - `parse_docs_section(text, path) -> DocsSection | None`: `None` when the text has no `## Survey — task` section or its result is `none`, and a `RecordError` wherever `parse_docs_targets` raises one.
- [ ] Parse an entry in one place, used by both functions, so the two can never disagree. `parse_docs_targets`, `read_docs_targets` and their classes keep their names, values and messages, because `devscene-run-report` imports them.
- [ ] `survey_range.py`: `read_survey_range(repo_root, config, branch, *, end: str | None = None)`. With `end`, the range ends at that commit in place of `HEAD`, resolved with `git rev-parse --verify`; a value git does not know as a commit, or an empty one, is a `RecordError` with a one-line message. Without it nothing changes.
- [ ] Tests: each field of an open, a written and a skipped entry; an entry with the path `none`; empty hints; a section before and after another run's; both `None` cases; each `RecordError` with its exact message. For the range: an `end` older than `HEAD` gives that commit in both commands and leaves out a later change; an unknown and an empty `end` are refused.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_targets.py` passes, with every case it held before unchanged.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_survey_range.py` passes.

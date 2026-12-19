### Task 5 — Read and write the docs target list in the flow host's records

**Goal:** Give `devscene_flow_host.records` the one module that knows the target list's line forms: it reads a survey section, and it builds one. The driver writes with it (Tasks 8 and 9) and the run summary reads with it (Task 14), so both use the same forms.

**Where this task stops.** It commits nothing and decides nothing. `devscene-run-report` has its own reader today, `devscene-run-report/src/devscene_run_report/records/docs_targets.py`. Leave it alone: Task 14 removes it and imports this one.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/docs_targets.py` (new)
- `devscene-flow-host/tests/test_docs_targets.py` (new)

**Work:**

- [ ] Copy the reader over with its behaviour and messages unchanged: `SkippedTarget(slug, cause)`, `DocsTargets(written, skipped, open)`, `NothingToDocument(reason)`, `NoDocsTargetList()`, and the constants. Split it in two: `parse_docs_targets(text: str, path: Path) -> DocsTargets | NothingToDocument | NoDocsTargetList`, which reads the `## Survey — task` section of `text` and names `path` in its `RecordError`s; and `read_docs_targets(repo_root: Path, state_dir: str, branch: str)`, which is `NoDocsTargetList()` when `committed_text` is `None`, else `parse_docs_targets` over it.
- [ ] Add `SURVEY_HEADING_PREFIX: Final = "## Survey — "`, with `TASK_SURVEY_HEADING` built from it, and `has_survey_section(text: str) -> bool`, true when any line opens with the prefix.
- [ ] Add the builders, in the format of `plugin/instructions/docs_phase_instructions.md` → `## The target list`:
  - `SurveyTarget(action, slug, output_path, reason, hints)`, a frozen dataclass;
  - `targets_section(surveyed: str, targets: Sequence[SurveyTarget]) -> str`, the task heading, `- surveyed: <commit>`, `- result: targets`, then each target as a `[ ]` entry with its `  - reason:` and `  - hints:` lines, nothing after the colon for empty hints;
  - `nothing_section(surveyed: str, reason: str) -> str`, with `- result: none` and `- reason: <reason>`;
  - `with_section(text: str | None, branch: str, section: str) -> str`, which appends the section after one blank line, opening a new file (`None`) with `# Documentation targets — <branch>`, keeps the existing text as an exact prefix, and ends in one newline.

  Each value goes through `records/text.py` → `one_line` and is stripped. Raise `ValueError` with a one-line message for anything the reader would refuse or misread: no targets, an action other than `new` or `update`, a slug that is empty or holds a backtick, an empty path, the path `none`, an empty reason, a slug given twice.
- [ ] Write the docstring's *"The rule:"* (the writer of every form is that instructions file or this module; no bash reader exists) and its *"Deliberately not covered"*, carried over from the copied module.
- [ ] `tests/test_docs_targets.py`: port every case of `devscene-run-report/tests/test_docs_targets.py`, using `round_fixtures.git`. Add cases for each builder against a literal text, for each `ValueError`, and one round trip: a list built by `with_section` and committed reads back as `DocsTargets(written=0, skipped=(), open=2)`, or as `NothingToDocument` with its reason.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_targets.py` passes.
- The module imports only the standard library and `devscene_flow_host.records`.
- Every expected text in the tests is a literal, never the output of the code under test.

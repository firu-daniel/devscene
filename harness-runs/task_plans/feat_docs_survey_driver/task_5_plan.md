### Task 5 — Read the docs target list in the flow host's records and build it from templates

**Goal:** Give the flow host the two halves of the target list's format: a `records` module that reads a survey section, and a `host` module that builds one from `.md` templates. The driver builds with the second (Tasks 8 and 9), and the run summary reads with the first (Task 14).

**Where this task stops.** It commits nothing and decides nothing. `devscene-run-report` has its own reader today, `devscene-run-report/src/devscene_run_report/records/docs_targets.py`. Leave it alone: Task 14 removes it and imports the reader this task adds.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/docs_targets.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/docs_target_list.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_templates/list_title.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_templates/section_targets.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_templates/target.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_templates/section_none.md` (new)
- `devscene-flow-host/tests/test_docs_targets.py` (new)
- `devscene-flow-host/tests/test_docs_target_list.py` (new)

**Work:**

- [ ] `records/docs_targets.py`, which only reads: copy the reader over with its behaviour and messages unchanged: `SkippedTarget(slug, cause)`, `DocsTargets(written, skipped, open)`, `NothingToDocument(reason)`, `NoDocsTargetList()`, and the constants. Split it in two: `parse_docs_targets(text: str, path: Path) -> DocsTargets | NothingToDocument | NoDocsTargetList`, which reads the `## Survey — task` section of `text` and names `path` in its `RecordError`s; and `read_docs_targets(repo_root: Path, state_dir: str, branch: str)`, which is `NoDocsTargetList()` when `committed_text` is `None`, else `parse_docs_targets` over it. Add `SURVEY_HEADING_PREFIX: Final = "## Survey — "`, with `TASK_SURVEY_HEADING` built from it, and `has_survey_section(text: str) -> bool`, true when any line opens with the prefix.
- [ ] The four templates, in the format of `plugin/instructions/docs_phase_instructions.md` → `## The target list`. They hold all of the list's fixed text; only the values of their `<…>` tokens come from code:
  - `list_title.md`: `# Documentation targets — <branch>`;
  - `section_targets.md`: `<heading>`, `- surveyed: <surveyed>`, `- result: targets`, then `<entries>`, one per line;
  - `target.md`: ``- [ ] `<slug>` · <action> · <output_path>``, `  - reason: <reason>`, `  - hints:<hints>`, where the value of `<hints>` is empty, or one space and the hints;
  - `section_none.md`: `<heading>`, `- surveyed: <surveyed>`, `- result: none`, `- reason: <reason>`.
- [ ] `host/docs_target_list.py`, the builders, modelled on `host/clarification_digest.py`: a `Final` for the template directory and one per template file, each read through `importlib.resources` less its one trailing newline and filled in one pass by `host/loop_prompts.py` → `render_loop_template`, so a token inside a value stays literal. The heading is `TASK_SURVEY_HEADING`, imported from `records/docs_targets.py`.
  - `SurveyTarget(action, slug, output_path, reason, hints)`, a frozen dataclass;
  - `targets_section(surveyed: str, targets: Sequence[SurveyTarget]) -> str` and `nothing_section(surveyed: str, reason: str) -> str`;
  - `with_section(text: str | None, branch: str, section: str) -> str`, which appends the section after one blank line, opens a new file (`None`) with the title, keeps the existing text as an exact prefix, and ends in one newline.

  Each value goes through `records/text.py` → `one_line` and is stripped. Raise `ValueError` with a one-line message for anything the reader would refuse or misread: no targets, an action other than `new` or `update`, a slug that is empty or holds a backtick, an empty path, the path `none`, an empty reason, a slug given twice.
- [ ] Write each module's docstring with *"The rule:"* and *"Deliberately not covered"*. The reader's says the writer of every form is that instructions file or `host/docs_target_list.py`, says no bash reader exists, and carries over the copied module's exclusions.
- [ ] Tests. `test_docs_targets.py`: every case of `devscene-run-report/tests/test_docs_targets.py`, using `round_fixtures.git`, and `has_survey_section`. `test_docs_target_list.py`: each builder against a literal text, one with empty hints; a value holding `<reason>` kept literal; each `ValueError`; and one round trip, where a list built by `with_section` and committed reads back through `read_docs_targets` as `DocsTargets(written=0, skipped=(), open=2)`, or as `NothingToDocument` with its reason. The literal texts of two whole lists, from `with_section(None, "feat_docs", …)`, are these, which Task 14 commits as the driver's lists:

  ```
  # Documentation targets — feat_docs

  ## Survey — task
  - surveyed: 0123456789abcdef0123456789abcdef01234567
  - result: targets
  - [ ] `guide` · new · docs/guide.md
    - reason: a new command
    - hints: the command's flags
  - [ ] `index` · update · docs/INDEX.md
    - reason: the index lists every document
    - hints:
  ```

  ```
  # Documentation targets — feat_docs

  ## Survey — task
  - surveyed: 0123456789abcdef0123456789abcdef01234567
  - result: none
  - reason: no product-code changes
  ```

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_targets.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_target_list.py` passes.
- `records/docs_targets.py` imports only the standard library and `devscene_flow_host.records`, and builds no text of the list.
- Every expected text in the tests is a literal, never the output of the code under test.

**Deviations from plan:**

- **Assumption:** `with_section` opens an empty existing text (`""`) with the title, as it does `None`. The plan names only `None`; a list with no title would not be in the format, and the choice is one expression in `host/docs_target_list.py`, so it is reversible.

### Task 2 — Read the survey sections that stand before a run's own

**Goal:** Give the target list's reader a function that returns every survey section standing before a run's own section, each with its run, its surveyed commit and its entries, so later tasks can find the last survey and the targets left open.

**Where this task stops.** The reader returns values and decides nothing. Moving targets is Task 3's; using the surveyed commit is Task 4's and Task 6's. `DocsSection.follows_another` and `has_survey_section` stay: `host/docs_survey_step.py` still reads them, and Task 6 removes what it no longer needs.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/docs_targets.py`
- `devscene-flow-host/tests/test_docs_targets.py`

**Work:**

- [ ] `docs_targets.py`: add a frozen dataclass `SurveySection` with these fields:
  - `run: str`, the heading's text after `SURVEY_HEADING_PREFIX`;
  - `line: int`, the index of the heading among the text's lines split at `"\n"`;
  - `surveyed: str`, `""` when the section has no `- surveyed:` line;
  - `targets: tuple[DocsTarget, ...]`, `()` for a section with `result: none`.
- [ ] `docs_targets.py`: add `earlier_sections(text: str, path: Path, *, run: str = TASK_RUN) -> tuple[SurveySection, ...]`: every survey section before the first heading of `run`, in file order, and every survey section of the text when `run` has none. A section after `run`'s own is never read. Find each section by its position and not by its heading's text, so two sections under one heading are both returned. A `## ` line that is no survey heading ends a section and is no section itself.
- [ ] `docs_targets.py`: a malformed section among them is a `RecordError`, by the rules and messages the reader already has: `_parse` and the new function share one parser of a section at a position. The messages of `parse_docs_targets` and `parse_docs_section` do not change. State the function in the module docstring's rule, and correct the *"Any section but `run`'s"* line.
- [ ] `test_docs_targets.py`: add a case for each of these:
  - a list with no section, and one with only the run's own, give `()`;
  - two earlier sections, one with targets and one with `result: none`, are given in order with every field;
  - with no section of the run, all sections are given;
  - a section after the run's own is not given, even a malformed one;
  - `run=review_round_run(2)` gives the task's section and round 1's;
  - a malformed earlier section is a `RecordError` with its exact message;
  - a section with no `surveyed` line gives `""`.

**Verification:**

- `tests/test_docs_targets.py` passes, its existing cases unchanged.
- For a text with `\r\n` line ends, `line` is the index of the heading in `text.split("\n")`.

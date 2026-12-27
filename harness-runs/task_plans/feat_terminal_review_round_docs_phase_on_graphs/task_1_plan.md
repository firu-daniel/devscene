### Task 1 — Make the flow host own the docs phase's rules

**Goal:** The rules of the documentation phase that only code follows are stated by the flow host's modules and held by literal tests. No test of this package then needs them in the plugin's instruction file, whose copy Task 19 removes.

**What is there.** `plugin/instructions/docs_phase_instructions.md` was the owner while a session ran the phase, and these held the code to it:

- `tests/test_docs_survey_agreement.py` compares the list of paths that need no survey with `host/docs_survey.py`, and the two command pairs with `records/survey_range.py`.
- `tests/test_docs_target_edits.py` → `test_the_literals_are_those_of_the_instructions` looks up `MOVED_CAUSE` and `MISSED_REASON` in the document.
- The docstrings of `host/docs_survey.py`, `host/docs_target_edits.py`, `host/docs_target_list.py`, `records/docs_targets.py`, `records/survey_range.py` and `records/branch_artifacts.py` cite its sections as the owner.

**What stays in the document,** and may still be cited: the five dispatch blocks, under the headings `## What to survey` → `### The survey dispatch` and `## Loop` → `### The document dispatch`, `### The revision dispatch`, `### The review dispatch`, `### The INDEX dispatch`. The graphs' `promptSource` values and `tests/core_agreement.py` go by them.

**Where this task stops.** No behaviour changes and the plugin file is not edited. `devscene-run-report`'s docstring is Task 12's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_survey.py`, `devscene-flow-host/src/devscene_flow_host/host/docs_target_edits.py`, `devscene-flow-host/src/devscene_flow_host/host/docs_target_list.py`
- `devscene-flow-host/src/devscene_flow_host/records/docs_targets.py`, `devscene-flow-host/src/devscene_flow_host/records/survey_range.py`, `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py`
- `devscene-flow-host/tests/test_docs_survey_agreement.py` (deleted)
- `devscene-flow-host/tests/test_docs_survey.py`, `devscene-flow-host/tests/test_survey_range.py`, `devscene-flow-host/tests/test_docs_target_edits.py`
- `devscene-flow-host/tests/test_docs_target_list.py`, `devscene-flow-host/tests/test_docs_targets.py`, `devscene-flow-host/tests/test_branch_artifacts.py`, their module docstrings only

**Work:**

- [ ] `docs_target_list.py`'s docstring owns the target list's format. State what the code and its templates do not show at a glance: the section heading per run, the three marks and what each means, that a `[-]` entry is never tried again, that sections are only added at the end, and `none` as a path. The other modules' docstrings point to it.
- [ ] `docs_survey.py` owns the list of paths that need no survey, and says that a path is added only by changing the tuples. `survey_range.py` owns the two command pairs, and which of them is used when. `branch_artifacts.py` names no document for the docs paths.
- [ ] `test_docs_survey.py` holds both tuples as literals, in order. `test_survey_range.py` holds the names command and the diff command of each pair as whole literals, with the exclusions, and with the default branch in place of a missing `origin` ref.
- [ ] `test_docs_target_edits.py` holds the two literals, `moved to <run>` and `reported as missed by the review of <slug>`, as text. `_INSTRUCTIONS` goes.
- [ ] Delete `test_docs_survey_agreement.py`, and every sentence in this package's sources and tests that names it.

**Verification:**

- `git grep -nE "test_docs_survey_agreement|## The target list|### Paths that need no survey" -- devscene-flow-host`: no hit in a source or a test.
- The five edited suites pass. No expected value in them is taken from the module under test.
- The diff of the six source modules touches docstrings and comments alone.

**Deviations from plan:**

- **Assumption:** "names no document for the docs paths" in `branch_artifacts.py` covers `DOCS_TARGETS`, `DOCS_NEEDS_REVIEW` and `DOCS_REVIEWS`, the three that cited `docs_phase_instructions.md`. `DOCS_CHECKLIST` and `DOCS_PARITY_GAPS` still cite `docs_orchestration_instructions_autonomous.md`, a different document this task does not discuss. Reversible: a docstring sentence.

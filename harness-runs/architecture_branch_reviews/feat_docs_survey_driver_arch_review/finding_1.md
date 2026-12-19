### 1. Move the survey range's git reader into the records layer

**Site:** `devscene-flow-host/src/devscene_flow_host/host/docs_survey.py` → `read_survey_range` (*"surveyed = os.fsdecode(_read(repo_root, "rev-parse", "HEAD")).strip()"*), with `SurveyRange`, `_base`, `_verify`, `_read`, `_command` and `_first_error_line`.

**Problem.** `.claude/context/devscene-flow-host.md` → `## The internal layers` places a new module by its work: *"Reading a record into a value is `records`; answering a GraphScene protocol over it, or a harness rule over it, is `host`"*. `host/docs_survey.py` does both kinds of work:

- `needs_survey`, with its two path lists, is a harness rule over values. It belongs in `host`.
- `read_survey_range` runs `git rev-parse` and `git diff`, parses the output into the frozen `SurveyRange`, raises `RecordError` for a refused call, and decides nothing. That is a reader.

Every other reader of git state in this package is in `records`: `git_tracked.py`, `unit_commits.py`, `worktree_status.py`, `worktree_branch.py` and `round_evidence.py`. Before this branch, no `host` module ran a git read itself. The new reader also repeats the "refused call becomes a `RecordError` with git's first stderr line" code those modules hold.

**Why this is a Should Fix.** No import contract is broken and the program's result is correct, so no observable wrong result can be named.

**Fix.**

1. Create `devscene-flow-host/src/devscene_flow_host/records/survey_range.py`. Move `SurveyRange`, `read_survey_range`, `_base`, `_verify`, `_read`, `_command` and `_first_error_line` into it unchanged. Its docstring states under *"The rule:"* the two bullets of `host/docs_survey.py` on `read_survey_range` and on refused git calls, says that no bash reader of this range exists and that the commands are those of `plugin/instructions/docs_phase_instructions.md` → `## What to survey`, and lists the since-last-survey pair under *"Deliberately not covered"*.
2. Keep `needs_survey`, `_covering_directories`, `_has_listed_name`, `NO_SURVEY_DIRECTORIES`, `NO_SURVEY_FILE_NAMES` and the three entry constants in `host/docs_survey.py`. Cut its docstring and imports to match.
3. Import `SurveyRange` and `read_survey_range` from `devscene_flow_host.records.survey_range` in `host/docs_survey_dispatch.py`, `host/docs_survey_step.py`, `tests/test_docs_survey_agreement.py`, `tests/test_docs_survey_dispatch.py`, and wherever `tests/test_docs_survey_step.py` names either.
4. Move the range cases of `tests/test_docs_survey.py` to a new `tests/test_survey_range.py`, with the header `.claude/context/conventions.md` → `## The testing bar` requires: the remote base, a commit only the default branch holds, the local fallback, neither base existing, a refused call, the branch's own run artifacts, and the non-ASCII name. Keep the `needs_survey` cases where they are. The moved-file case uses both functions and stays with them.
5. Update the text that names the old place: the `host` and `records` rows and the docs-survey text of `devscene-flow-host/README.md`; the header of `tests/test_docs_survey_agreement.py`; the *"Which paths need a survey and the range's commands"* line of `tests/test_docs_survey_step.py`; `docs/instruction-files.md` → **A change to `### Paths that need no survey` or to the whole-branch commands**, which must name both modules; and the suite list in `docs/flow-graph-walker.md` → `### Phase D — the docs survey row` → **Not yet run.**

Do not replace `_base` with `records/unit_commits.py` → `read_branch_commits(...).base`: that call decodes every commit message and fails on one that is not UTF-8, which would lose a survey the current code makes.

**Deviations from plan:**

- The non-ASCII case also asserted `needs_survey`. The moved case asserts the name read, and its `needs_survey` half is a `docs/żółw.md` row of `tests/test_docs_survey.py` → `test_a_path_is_placed_by_its_directory_or_its_last_segment`.
- The two `docs/` edits of step 5 are outside the `devscene-flow-host` layer's path and are left to this finding's `general` layer.

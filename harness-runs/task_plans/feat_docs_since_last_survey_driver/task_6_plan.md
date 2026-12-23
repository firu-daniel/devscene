### Task 6 — Survey after another run's section and continue a section that follows one

**Goal:** Make the docs row's `check` handle a list with another run's section itself: continue this run's section where it stands after another's, and otherwise survey what changed since the last survey and take over the open targets, with no hand-off to the engine session.

**Depends on:** Tasks 1, 2, 3, 4 and 5, which give:

- `read_survey_range(repo_root, config, branch, *, end=None, since=None)`: since a commit in the branch's history, else the whole branch; `""` means the whole branch.
- `earlier_sections(text, path, *, run=TASK_RUN)`: the survey sections before the run's own, all of them when the run has none, each with `surveyed` and `targets`; a malformed one is a `RecordError`.
- `section_text(text, *, run=TASK_RUN) -> str | None` and `with_taken_over(text, docs_root, *, run=TASK_RUN) -> str` in `host/docs_target_edits.py`; the second applied twice equals once.
- `with_section(text, branch, section) -> str` in `host/docs_target_list.py`, already there: the text with a section appended.
- `write_section(*, repo_root, state_dir, branch, docs_root, section) -> tuple[str, ...]` and `TAKEN_OVER_LINE` (token `{slugs}`) in `host/docs_survey_dispatch.py`: the section and the takeover in one write, returning the slugs taken over.
- `NextDocsTarget` already gives each document its own range for a section that follows another.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py`
- `devscene-flow-host/src/devscene_flow_host/records/docs_targets.py` — remove `DocsSection.follows_another`, which nothing reads after this task.
- `devscene-flow-host/tests/test_docs_survey_step.py`
- `devscene-flow-host/tests/test_docs_targets.py`, `devscene-flow-host/tests/test_docs_survey_run.py`, `devscene-flow-host/tests/test_docs_survey_drive.py` — only the cases that assert the removed hand-offs or the removed field.

**Work:**

- [ ] `_decide`, `HEAD`'s list holds this run's section: an empty survey is `nothing` as today. For targets, read the earlier sections too: when they parse, the answer is `open`, whichever run wrote the section; when one does not, it is `UNREADABLE_LINE` and `listed`. The file on disk is not touched. Remove `FOLLOWS_LINE`, `OTHER_RUN_LINE` and `follows_another`.
- [ ] `_decide`, `HEAD`'s list holds only other runs' sections: one that does not parse is `UNREADABLE_LINE` and `listed`. Otherwise `HEAD`'s text is the only source for those sections, whatever is on disk:
  - The disk's list has a valid section of this run, left by a drive or a session that ended before its commit: the list is rewritten as `HEAD`'s text, that section appended by `with_section`, then `with_taken_over`, and the answer is `written`. This repairs an edit cut short between adding a target and marking it moved, in either order. Write only when the bytes change.
  - Any other disk text that differs from `HEAD`'s, a missing file and a broken section of this run included, is put back with one `DISCARDED_LINE`, then read once more. One that still differs is `not_surveyed`, so no section is ever appended to a list that lost the earlier ones.

  With no survey section at `HEAD`, a list on disk is handled as today, with one exception: a list that holds only other runs' sections and is not at `HEAD` is put back, too.
- [ ] `_decide`, the range: `since` is the `surveyed` commit of the last earlier section, and `None` with no earlier section. When a changed path needs a survey, the state takes the range, `survey`. When none does, no survey is dispatched and the section `no product-code changes` is written through `write_section`: with nothing taken over, `SKIPPED_LINE` as today; otherwise `NOT_NEEDED_LINE`, `"docs phase: no product-code changes since the last survey — not surveyed"`, then `TAKEN_OVER_LINE`. Both answer `written`. The commit node needs no change: it ticks `Dd` for an empty section only, and puts a refused list back to `HEAD`'s bytes.
- [ ] Rewrite the module docstring's rule for `check_docs_survey` to these cases, and drop its *"Deliberately not covered"* line on the since-last-survey range.
- [ ] Tests. In `test_docs_survey_step.py`, replace the two hand-off cases and add one for each branch above: both half-made edits on disk, an uncommitted tick in another run's section put back, a missing file, a file that cannot be put back, the range from the last of two sections, a last survey not in the history, nothing to survey with and without open targets, a refused commit that restores the earlier sections, and a malformed earlier section with and without this run's. In the other three suites, change only what asserted a hand-off for another run's section: `test_docs_survey_run.py`'s case and `test_docs_survey_drive.py`'s two become a committed earlier section that does not parse, still handed off at `Dd` untouched, and their headers say so.

**Verification:**

- `tests/test_docs_survey_step.py`, `tests/test_docs_targets.py`, `tests/test_docs_survey_run.py` and `tests/test_docs_survey_drive.py` pass.
- `git grep -nE "follows_another|FOLLOWS_LINE|OTHER_RUN_LINE" -- devscene-flow-host/src devscene-flow-host/tests` prints nothing.
- Every case for a list with no section, or with only this run's, passes unchanged.
- The graph file `cli/templates/scripts/flows/task_docs_survey.graph.json` is not changed: each answer above is an outcome its `check` node already has.

**Deviations from plan:**

- `devscene-flow-host/tests/test_docs_target_edits.py` is changed too, although no target names it: its helper `_own` built a `DocsSection` with the removed field.
- `test_an_unanticipated_error_is_not_surveyed_with_a_cause_on_one_line` keeps its assertions, but its stand-in for `read_survey_range` now accepts keyword arguments, because the check passes `since`.
- **Assumption:** an empty survey of this run at `HEAD` is `nothing` even when an earlier section does not parse, since the plan reads the earlier sections "for targets" only; reversible, one line moves.

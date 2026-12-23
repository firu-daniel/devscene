### Task 4 — Give each document the range its target needs

**Goal:** Make `NextDocsTarget` hand the writer and the reviewer the whole branch's changes for a target taken over, and only what changed since the earlier survey for every other target.

**Depends on:** Tasks 1, 2 and 3, which give:

- `read_survey_range(repo_root, config, branch, *, end=None, since=None)` in `records/survey_range.py`: the range from `since` to `end` when `since` is a commit in `end`'s history, else the whole branch up to `end`. `""` and `None` mean the whole branch.
- `earlier_sections(text, path, *, run=TASK_RUN)` in `records/docs_targets.py`: the survey sections before the run's own, in file order, each with `surveyed` and `targets`. A malformed one is a `RecordError`.
- `taken_over_slugs(earlier, section, *, run=TASK_RUN)` in `host/docs_target_edits.py`: the slugs of the section's entries that were taken over.

**Where this task stops.** The graph's `check` still hands a list with an earlier section to the engine session, so no drive reaches these cases until Task 6 opens them. This suite calls the step directly.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py`
- `devscene-flow-host/tests/test_docs_next_target.py`

**Work:**

- [ ] Read the earlier sections from the same text as the run's own. A `RecordError` there puts the list back and reads it once more, as a malformed section of the run does today.
- [ ] Set `DocsDocumentsState.range` for the target that is chosen:
  - a target in `taken_over_slugs`: the whole branch up to the section's `surveyed` commit;
  - any other target, the index this run adds included: from the `surveyed` commit of the section just before the run's own, or the whole branch when there is no such section, up to the section's `surveyed` commit.

  The range is set on every answer that leads to a dispatch, a resumed `review` and `revise` included, so a drive that starts there reads the same changes. Where the range up to `surveyed` cannot be read, `RANGE_LINE` and the whole branch up to `HEAD` stay as today.
- [ ] A taken-over entry that `is_index_step` recognises answers `WRITE_NODE`, not `INDEX_NODE`. The engine session writes and reviews a carried index as an ordinary target, and the index dispatch raises `ValueError` when the section has no written document. The index this run adds itself still answers `INDEX_NODE`.
- [ ] Update the module docstring: the range rule, the carried index, and drop *"A section that follows another run's: the engine session's."*.
- [ ] `test_docs_next_target.py`: let the planted run take an earlier section with its own surveyed commit, and add a case for each of these, asserting `range.names` and both commands:
  - a target of this survey gets only the later commits;
  - a taken-over target, and a missed document its review reported, get the whole branch;
  - a missed document of a target not taken over gets the later commits;
  - the same ranges at `review` and at `revise`;
  - an earlier surveyed commit that is not in the branch's history gives the whole branch;
  - two earlier sections: the nearer one is the start;
  - a taken-over index alone in the section answers `write`, and `review` once written;
  - an earlier section broken on disk is put back.

**Verification:**

- `tests/test_docs_next_target.py` passes, its existing cases unchanged: a list with only this run's section gets the whole branch for every target.
- The run's `answer()` helper, which asks twice with nothing changed, agrees in every new case.

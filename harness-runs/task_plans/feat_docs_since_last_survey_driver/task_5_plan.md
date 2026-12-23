### Task 5 — Take over open targets in the edit that writes the survey's section

**Goal:** Make `write_section` add the run's section and move the earlier sections' open targets in one write of the list, so both land in one commit.

**Depends on:** Tasks 2 and 3, which give:

- `earlier_sections(text, path, *, run=TASK_RUN)` in `records/docs_targets.py`: the survey sections before the run's own, each with `targets`; every section when the run has none. A malformed one is a `RecordError`, which is not a `ValueError`.
- `with_taken_over(text, docs_root, *, run=TASK_RUN) -> str` in `host/docs_target_edits.py`: the text with every `[ ]` entry of an earlier section added to the run's section, unless its slug is there, and marked `[-]` with the cause `moved to <run>` where it stood. A run's section with `result: none` that receives an entry becomes `result: targets`. The text must already hold the run's section.

**Where this task stops.** It writes the list. Deciding whether to survey, and what an earlier drive left on disk, is Task 6's; `check` still never surveys a list with another run's section.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py` — the one call of `write_section` in `_decide`, for its new argument only.
- `devscene-flow-host/tests/test_docs_survey_dispatch.py`

**Work:**

- [ ] `write_section(*, repo_root, state_dir, branch, docs_root, section) -> tuple[str, ...]`: append the section, apply `with_taken_over`, write the whole list once through `replace_file`, and return the slugs taken over, each once, in file order. With nothing to take over, the bytes written are those of today. On any failure the list is unchanged.
- [ ] `DocsSurveyExecutor`: pass the state's docs root. When slugs were taken over, narrate one `TAKEN_OVER_LINE`, `"D: docs targets taken over from an earlier survey: {slugs}"`, the slugs joined by `", "`. After `targets_none`, `NOTHING_TO_WRITE_LINE` is still narrated first. A `RecordError` from the write is `Failed("agent")` with its cause on one line, since asking the agent again cannot repair the list.
- [ ] `docs_survey_step.py`: pass `config.docs_root` to the call. Nothing else in that module changes here.
- [ ] Update the dispatch module's docstring: a section is written together with the targets it takes over, and what a malformed earlier section becomes.
- [ ] `test_docs_survey_dispatch.py`: update the existing `write_section` call, and add a case for each of these, with whole-list literals:
  - `targets` after a section with an open, a written and a skipped entry;
  - a target both name;
  - `targets_none` with an open entry before it gives `result: targets` with that entry, and with none gives `result: none`;
  - the taken-over line and its order;
  - a refused answer, and an earlier section broken on disk, leave the list byte for byte.

**Deviations from plan:**

- **Assumption:** `write_section` takes `docs_root: str | None` and raises `ValueError` for `None`. `HarnessConfig.docs_root` is optional and `_decide` does not narrow it, so a plain `str` would not typecheck without a second change in `docs_survey_step.py`, which this task forbids. Reversible: one annotation and one check.
- **Assumption:** the slugs returned and narrated include one the new section also names, since its earlier entry is marked `moved to task` like the others. Reversible: one filter.

**Verification:**

- `tests/test_docs_survey_dispatch.py` passes.
- In the diff, `docs_survey_step.py` changes only in the `docs_root` argument of its one `write_section` call.

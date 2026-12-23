### Task 13 — Record the decision and correct the configuration and watcher documents

**Goal:** Record why the driver now handles a list with another run's section, and correct every statement in `docs/` and the configuration schema that still sends such a list to the engine session.

**Depends on:** Tasks 6, 7 and 8. The behaviour to describe, all of it in `devscene-flow-host/src/devscene_flow_host/`:

- After another run's section, the driver surveys from the last section's surveyed commit, or the whole branch when that commit is not in the branch's history (`records/survey_range.py` → `read_survey_range`). Changes that came only from merging the default branch are not surveyed.
- This run's section and the takeover of open targets are one write and one commit. The earlier entry becomes `[-]` with the cause `moved to <run>`; a slug both name gets one entry (`host/docs_target_edits.py` → `with_taken_over`; `host/docs_survey_dispatch.py` → `write_section`).
- A target taken over, and a document its review reported as missed, are written and reviewed over the whole branch; every other one over what changed since the earlier survey (`host/docs_next_target.py`). A documentation index taken over is written and reviewed as an ordinary document.
- `HEAD`'s list is the only source for earlier sections: after an interruption this run's section is rebuilt on it (`host/docs_survey_step.py`).
- `Dd` stays open in two cases only: the committed list cannot be read, which means this run's section or one before it does not parse, and the docs phase was found off.

### Targets

- `docs/flow-graph-walker.md`
- `docs/config.md`
- `docs/watcher.md`
- `schemas/devscene.config.schema.json`

**Work:**

- [ ] `docs/flow-graph-walker.md`: after `### Phase D — the docs row writes the documents`, add `### Phase D — the docs row after another run's survey`, in the form of the sections beside it: `**Decision 2026-12-22 (`feat_docs_since_last_survey_driver`).**`, then one bullet per behaviour above with its **Reason:**, then what it supersedes (the `OTHER_RUN_LINE` bullet, the `FOLLOWS_LINE` bullet, and the cases listed for a `Dd` left open), then a **Not yet run.** line naming `test_docs_since_survey_drive.py` and `test_docs_since_survey_resume_drive.py`. Give as reasons: the engine session keeps its own docs phase for now, so both must cover the same changes and take over the same targets; and an uncommitted edit of an earlier section may be half made. The two earlier sections stay as they are: they record what was decided then.
- [ ] `docs/config.md` → the `execution.scriptDrivenPlanning` row: in *"only when the docs phase left it open, as it does for a target list holding another run's section before this run's or without one of this run's, a committed list it cannot read, and a docs phase it found off"*, keep the last two cases only.
- [ ] `schemas/devscene.config.schema.json` → the `scriptDrivenPlanning` description: in *"only when the docs row left it open, as it does for a target list that holds another run's section"*, name the two cases instead. No other key or value changes.
- [ ] `docs/watcher.md` → **The sequence: the driver, then the engine session, in one launch subshell.**: correct the sentence *"When the docs-survey row leaves `Dd` open — …"* to the two cases, and add the new heading to the list of `docs/flow-graph-walker.md` sections it cites.

**Verification:**

- Every hit of the command below is inside the three `### Phase D — the docs …` sections of `docs/flow-graph-walker.md`:

  ```
  git grep -nE "another run's section|OTHER_RUN_LINE|FOLLOWS_LINE" -- docs schemas
  ```

- `schemas/devscene.config.schema.json` is still valid JSON, and its diff touches one `description` string.
- Every symbol and test file the new section names exists on the branch.

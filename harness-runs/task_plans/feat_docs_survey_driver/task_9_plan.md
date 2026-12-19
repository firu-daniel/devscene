### Task 9 — Check for a survey, commit the target list and tick the docs entry

**Goal:** Add `host/docs_survey_step.py`: `DocsSurveyFunctions`, the function host of the `task_docs_survey` graph, with `DOCS_SURVEY_FUNCTIONS`, its table of step-mode outcomes.

**Constraint.** The docs phase is best-effort: no failure of the survey or of the list's commit blocks or parks the run. Only a tick that did not land may park. Model the module on `host/clarification_digest_step.py`.

**Depends on:**

- Task 1, the graph: `check` runs `check_docs_survey`, `commit` and `land` run `commit_docs_targets`, `tick` runs `tick_docs_survey`. After `check`, `listed` ends the walk with `Dd` as it is, while `nothing` and `not_surveyed` go to `tick`.
- Task 5, `records/docs_targets.py`: `parse_docs_targets(text, path)`, returning `DocsTargets`, `NothingToDocument` or `NoDocsTargetList`, or raising `RecordError`; `has_survey_section(text)`. And `host/docs_target_list.py`: `nothing_section(surveyed, reason)`.
- Task 6: `HarnessConfig.docs_root`, and `Dd` accepted by `flip_ledger_entry` and `PUSH_PROBLEMS`.
- Task 7, `host/docs_survey.py`: `read_survey_range(repo_root, config, branch)` and `needs_survey(names, config)`.
- Task 8, `host/docs_survey_dispatch.py`: `DocsSurveyState(range, docs_root)` and `write_section(repo_root=, state_dir=, branch=, section=)`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py` (new)
- `devscene-flow-host/tests/test_docs_survey_step.py` (new)

**Work:**

- [ ] `check_docs_survey` answers, in this order:
  1. Read the configuration. When it cannot be read, or `phases.docs` is not `True`: `listed`, logging `D: no docs survey: {cause}; the docs entry stays open`. The docs phase never ran, so `Dd` must not be ticked (`plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.5 Who flips`), and the drive hands off at `Dd` as it does today. `phases.docs` `True` with no `docs_root` is a failed survey: `not_surveyed`, with the cause.
  2. The list at `HEAD` has this run's section: `listed` for `DocsTargets`, `nothing` for `NothingToDocument`. A section that does not parse is `listed` with its cause logged, so the engine session deals with it. Never change the file on disk here: an ended session may have left a tick in it.
  3. `HEAD`'s list has only another run's section: `listed`, logging that the engine session surveys what changed since. The driver does not port the since-last-survey range or the carried entries.
  4. The list on disk has a valid section for this run that `HEAD` lacks: `written`. One that does not parse is put back as below, and the check goes on.
  5. Otherwise `read_survey_range`. When `needs_survey` is false, write `nothing_section(surveyed, "no product-code changes")`, log `docs phase: no product-code changes — skipped` and answer `written`. Else keep the range and docs root in the state and answer `survey`.

  Any `Exception` after step 1 is `not_surveyed`. Each `not_surveyed` logs `D: the docs survey was not made: {cause}` and adds one `silent-failure` observation.
- [ ] `commit_docs_targets` reads the list on disk first. With no valid section for this run it answers `recheck`, which returns to `check`: a job or a reset run copy can lose an uncommitted list. Otherwise it calls `commit_artifact_retrying` with the kind `docs-targets` and `push=True`, with `flip="Dd"` only for `NothingToDocument`, and judges the result with `landed_wrong_reason`. Landed, or nothing to commit, is `committed`, logged `D: docs target list committed: {sha} {subject}`, then `report_push`.
- [ ] A refused or wrongly landed commit logs `D: the docs target list was not committed: {cause}` and adds one `silent-failure` observation. When `HEAD` now holds the section after all, answer `recheck`. Otherwise put the list back and answer `not_committed`. Putting back means: write `HEAD`'s bytes, or delete the file when `HEAD` has none, then run `git reset --quiet -- <list>` through `run_git`, with `-c core.hooksPath=/dev/null` before `reset`, because a refused commit can leave the list staged and `refresh-branch.sh` refuses a staged change. A failure to put it back is one log line and changes no outcome.
- [ ] `tick_docs_survey` is `host/entry_ticks.py` → `tick_entry` over `DOCS_ENTRY`, its errors mapped by `commit_failure`.
- [ ] `test_docs_survey_step.py`, over a real git worktree and a stub wrapper, covers every answer above, including: `phases.docs` `false`, a `phases.docs` that is not a boolean, and an unreadable configuration, each `listed` with the ledger unchanged and no commit; `phases.docs` `true` with no `docs.root`, `not_surveyed`; a list on disk but not at `HEAD`, committed without a survey; a session's uncommitted tick left untouched; `--flip Dd` on an empty survey only; a refused new list gone from disk and from `git status --porcelain`; a ref lock that never clears; a refused tick. Assert that the table binds exactly the graph's functions.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_survey_step.py` passes.
- No path through `check_docs_survey` or `commit_docs_targets` returns a `Failed`.

**Deviations from plan:**

- A list on disk that does not parse and cannot be put back is `not_surveyed`, where the plan says the check goes on. A survey section written after the broken one would never be read, so `commit_docs_targets` would answer `recheck` and the walk would survey again without end.
- **Assumption:** the step-mode outcome of `check_docs_survey` in `DOCS_SURVEY_FUNCTIONS` is `survey`, which the plan leaves open. Reversible: no session walks this graph, so nothing records it.
- **Assumption:** a commit that landed wrong also reports its push through `report_push`, as `host/clarification_digest_step.py` does. Reversible: it changes no outcome.

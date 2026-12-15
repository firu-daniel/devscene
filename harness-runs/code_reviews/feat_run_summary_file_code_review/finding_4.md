### 4. `docs/remote-execution.md` still gives a task run's headless-QA line in the old form, and names the wrong owner for the new wording

**File:** `docs/remote-execution.md` (`**What the run records.**`, the bullet opening "the Done summary's QA line reads")

The bullet's first sentence says a run's Done-summary QA line reads `` QA (Phase E): skipped — this run was launched headless by the watcher, … ``. That is no longer true for a task run. Its Done summary is now the run summary's task-run section, which renders `` - **QA:** skipped — this run was launched headless by the watcher, … `` under `### Phases`, plus `- **QA:** run /devscene:branch-qa-test <branch> from a terminal session before merging.` under `### Owed before branch merge`. `docs/development.md`'s headless-run check, reworded by this branch, already expects that form.

The bullet's second sentence says the task run's wording "is owned by the run summary template (`devscene-flow-host/src/devscene_flow_host/host/summary_templates/task_run.md`)". The template only carries the `{qa}` and `{owed_before}` placeholders. Both sentences are worded in `devscene-flow-host/src/devscene_flow_host/host/run_summary.py`: `_common`'s `HeadlessSkipped` arm and `_owed_before`.

This is a Should Fix: the operative check is `docs/development.md`'s, which is correct, so no step a reader follows here fails.

**Fix:** replace that bullet's text, up to the semicolon that ends it, with:

```
- a task run's Done summary — the task-run section of its run summary file — carries the skip twice, as `` - **QA:** skipped — this run was launched headless by the watcher, locally or on GitHub Actions, … `` under `### Phases` and as `- **QA:** run /devscene:branch-qa-test <branch> from a terminal session before merging.` under `### Owed before branch merge`, both worded by `devscene-flow-host/src/devscene_flow_host/host/run_summary.py` (`_common`, `_owed_before`); a user-review round's Done summary QA line reads `` QA (Phase QA): skipped — this round was launched headless by the watcher, … `` and ends by naming the terminal route, worded by its autonomous fork's `## Override K — headless QA skip (autonomous fork only)`;
```

This is a documentation-only change, so no test runs for it.

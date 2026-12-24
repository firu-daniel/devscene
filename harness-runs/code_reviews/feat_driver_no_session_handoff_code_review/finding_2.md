### 2. The watcher guide says the run summary reports an unreadable target list, which it does only when this run's own section is the broken part

**File:** `docs/watcher.md` — two sites, each located by "and the run summary says the list could not be read": the paragraph **The sequence: the driver, then the engine session, in one launch subshell.**, and step 6, **The driver runs the round's docs phase**

Both sites say that for a committed target list that cannot be read *"because it is not UTF-8 text or this run's section or one before it does not parse"*, the run summary says the list could not be read. The driver does treat all three cases as unreadable (`devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py` → `_decide`, which also calls `earlier_sections`). The run summary reads this run's own section alone (`devscene-flow-host/src/devscene_flow_host/records/docs_targets.py` → `read_docs_targets`), so a broken **earlier** section never reaches it.

A reader who follows the guide in that case looks for a line the summary does not have. The behaviour itself is right: the summary never reports the documents as written.

Confirmed with a probe, `bash scripts/python-service.sh --package devscene-run-report probe harness-runs/scratch/branch_review_probe.py`, over a committed list whose `## Survey — task` section has `- result: broken`, read for `user_review round 1`. `earlier_sections` raised `RecordError: unknown result 'broken' under '## Survey — task'`, `read_docs_targets` returned `NoDocsTargetList()`, and the summary's line was *"no target list for this run on the branch — the docs phase ended before its survey was committed; the cause is in the run log"*.

**Fix:** a documentation change only.

In the task run's paragraph, replace

> the cause is in the run log and the observations, and the run summary says the list could not be read.

with

> and the cause is in the run log and the observations. The run summary reads this run's section alone: it quotes the cause when the list is not UTF-8 text or that section does not parse, says there is no target list for this run when the list has no such section, and otherwise gives that section's own counts.

In step 6, replace

> the cause is in the run log and the observations, and the run summary says the list could not be read.

with

> and the cause is in the run log and the observations. The run summary reads the round's section alone, as on a task run.

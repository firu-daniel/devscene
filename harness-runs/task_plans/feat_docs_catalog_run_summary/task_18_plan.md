### Task 18 — Document the section in the watcher document

**Goal:** Have `docs/watcher.md` say that a docs catalog run ends with its own section of the run summary, who writes it, when the notification names it, and how a run stopped before it is reported.

**Depends on:** Tasks 5 to 9 and 11 to 13, whose behaviour it describes:

- the driver's documents graph ends with `write_summary` and `commit_summary`, run once no entry is open and before the end-of-run checks; the commit is `chore: Add run summary for <branch>`, pushed; a failure is logged and the run completes;
- on a run without the driver the engine session does the same through `run-summary.sh write-docs <branch>`, and gets no end-of-run checks;
- a stop of any kind but `park` over a finished checklist is `paused` / `unfinished` with or without a check configured, logged as `the run's closing steps are still owed: …`;
- the `completed` detail names the file when the committed file holds `## Docs catalog run`.

### Targets

- `docs/watcher.md`

**Work:**

- [ ] Step 7 and the `completed`, `paused` and driver-exit-table rows: a docs run's finished checklist after a driver stop is unfinished whether or not a check is configured. The rule for the other two engines stays.
- [ ] Step 8: add the docs run's clause, and take `a docs run's` out of the list of notifications that never carry one, leaving a docs run whose committed file has no such section.
- [ ] The `flows/docs_catalog_documents.graph.json` row and the `run-summary.sh` row: the two new nodes, and the `write-docs` verb with both of its callers, citing `plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## The run's section of the run summary`.
- [ ] **The sequence for a docs catalog run.**: add the step between the documents and the checks, and correct the steps on the checks and on completion. Name `test_docs_catalog_summary_drive.py` and `test_docs_catalog_summary_interruptions.py` among the suites that hold it.
- [ ] The summary sentence near the top of `### Script-driven planning (opt-in pilot)`: the driver's docs run includes the section.

**Verification:**

- `grep -n "docs run\|docs catalog run" docs/watcher.md` shows no passage that calls such a finished checklist `completed` after a driver stop, or that says its notification never names the file.
- Every quoted log text matches `cli/templates/scripts/autonomous-watcher.sh`.

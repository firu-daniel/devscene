### Task 20 — Record the decision and update the maintainer documents

**Goal:** Record what was decided for a docs catalog run's section and why, and tell maintainers which files change together.

**Depends on:** Tasks 1 to 17, whose behaviour the record states. The names it cites: `host/catalog_summary.py` → `CatalogSummary`; the graph nodes `write_summary` and `commit_summary`; `records/docs_catalog_scope.py` → `CatalogScope` and `records/docs_catalog_run.py` in `devscene-run-report`; `run-summary.sh write-docs`; `DOCS_CATALOG_HEADING` and its shell mirror `HR_DOCS_SUMMARY_HEADING`; `## The run's section of the run summary` in `plugin/instructions/docs_orchestration_instructions_autonomous.md`.

### Targets

- `docs/flow-graph-walker.md`
- `docs/instruction-files.md`
- `docs/cli.md`

**Work:**

- [ ] `flow-graph-walker.md`: add `### A docs catalog run's section of the run summary` after `### A docs catalog run's index and end`, dated 2026-12-24 and naming this branch, each decision with its reason:
  - one script writes the section for the driver and the engine session alike, once per branch, best-effort, before the end-of-run checks;
  - two nodes at the end of the documents graph rather than a graph of their own, so every signal and the time check cover them and nothing new is hashed or recorded;
  - this run's figures are what its own commits added, a commit being its own when it carries the branch's checklist, because the registers are shared by every branch;
  - `HEAD`'s file decides whether the section is owed, so a relaunch adds nothing and a killed fix is not committed as a section;
  - a docs run's driver stop over a finished checklist is always unfinished, because the boxes cannot show that the section is owed.
- [ ] Say there what it supersedes in the section above it: that a finished checklist with no check configured is `completed` after a stop. End with **Not yet run.**, naming what only a real run can show, and the suites that hold the rest.
- [ ] `instruction-files.md` → `### The docs-catalog loop`: a changed register line form reaches `devscene-run-report/src/devscene_run_report/records/docs_catalog_run.py`; a changed heartbeat opening reaches the same file, which counts `## [docs · ` blocks; a commit step that no longer stages the checklist breaks `records/docs_catalog_scope.py`; and the section's heading has the owner and mirrors named above, with `plugin/commands/branch-status.md`.
- [ ] `cli.md`, the paragraph on the scripts in `scriptsDir`: a docs catalog run's engine session runs `run-summary.sh` too, to write its section and take back one that could not be committed.

**Verification:**

- Every path, symbol and heading the new text cites exists.
- The earlier dated records in `docs/flow-graph-walker.md` keep their text, except where the new record says a passage no longer holds.

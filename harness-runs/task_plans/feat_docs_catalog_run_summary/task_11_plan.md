### Task 11 — Mirror the heading in the run library and describe the verb in the shipped files

**Goal:** Give the shell one spelling of the docs catalog section's heading, and have the files an adopter receives say that a docs catalog run adds its own section and who writes it.

**Depends on:** Task 1, whose `devscene-flow-host/src/devscene_flow_host/records/run_reports.py` → `DOCS_CATALOG_HEADING` owns the heading `## Docs catalog run`. Task 5, whose verb is `run-summary.sh write-docs <branch>`: it prints `written: <path>` or `unchanged: <path>` and the section, and exits `2` with nothing written while an entry is open or `phases.docs` is off.

**Where this task stops.** Tasks 13 and 14 call what it adds to the library: `HR_DOCS_SUMMARY_HEADING` and `hr_summary_holds_docs_only`.

### Targets

- `cli/templates/scripts/lib/harness-run-lib.sh` and `cli/test/ledger-phases.test.mjs`
- `cli/templates/scripts/run-summary.sh` and `cli/test/run-summary-script.test.mjs`
- `cli/templates/scripts/README.md`, `cli/README.md`, `cli/templates/state-dir/run_summaries/README.md`, `cli/templates/state-dir/docs_catalog/README.md`
- `cli/src/config/model.ts` — the comment on `scriptDrivenPlanning`.

**Work:**

- [ ] `harness-run-lib.sh`: add `HR_DOCS_SUMMARY_HEADING='## Docs catalog run'`, with a `MIRROR OF` note in the header naming its owner, and `hr_summary_holds_docs_only <summary_text>`: status `0` when a line is exactly that heading and no other line starts with `## `, else `1`; it prints nothing. Name both in the header's list. `ledger-phases.test.mjs` covers: the docs section alone, with a task run's section, with a round's, no section at all, and empty text.
- [ ] `run-summary.sh`: name `write-docs` in the header's routing sentence, `USAGE`, the verbs' paragraph and `EXIT CODES`. No code changes: every first argument but `report` already goes to `devscene-run-summary`. Extend the existing case of `run-summary-script.test.mjs` on `write-round` and `put-back` to `write-docs`.
- [ ] `run_summaries/README.md`: a docs catalog run appends one section too, headed `## Docs catalog run`, written by the same script, called by the run driver or by the engine session. A section of such a run that could not be committed is added by its next launch.
- [ ] `docs_catalog/README.md`, `cli/README.md` and `cli/templates/scripts/README.md`: where each says what the driver does once every box is ticked, what the documents graph does, or which verbs `run-summary.sh` hands over, add the section, before the end-of-run checks.
- [ ] `model.ts`: in the comment on `scriptDrivenPlanning`, add to the docs catalog run's part that the run's section of the run summary is committed before the `endOfRunChecks`, a failure being logged.

**Verification:**

- `npm test --workspace cli -- test/ledger-phases.test.mjs` and `npm test --workspace cli -- test/run-summary-script.test.mjs` pass.
- The library still sets no shell option, and the two new names run under Bash 3.2.
- None of these files says that only a task run or a round writes a section.

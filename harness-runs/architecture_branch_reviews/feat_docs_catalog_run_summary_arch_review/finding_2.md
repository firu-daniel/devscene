### 2. Use `holds_section` for the summary's own section test

**Site:** `devscene-run-report/src/devscene_run_report/render/run_summary.py` → `_held_section` (`if heading not in lines:`). The new owner is `devscene-flow-host/src/devscene_flow_host/records/run_reports.py` → `holds_section`.

**Grade:** Nice to Have

**Problem.** This branch adds `holds_section` to the flow host's records and declares it *"the one test of whether a summary's text holds a section"*. `append_section` still answers the same question with its own test inside `_held_section`. The two sides of one flow therefore use separate tests: the driver's `CatalogSummary` decides through `holds_section` whether the section is owed, and the script decides through `_held_section` whether to append it. They agree today, since both compare whole lines split on `\n`.

Rule: `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"*. The import is allowed: `render` may import `devscene_flow_host.records` (`.claude/context/devscene-run-report.md` → `## The internal layers`), and this module already imports from it.

**Fix.**

- [ ] In `run_summary.py`, import `holds_section` from `devscene_flow_host.records.run_reports`.
- [ ] In `_held_section`, replace `if heading not in lines:` with `if not holds_section(text, heading):`. The rest of the function, which finds the section's start and end, stays as it is.

Behaviour does not change, so no new test case is needed.

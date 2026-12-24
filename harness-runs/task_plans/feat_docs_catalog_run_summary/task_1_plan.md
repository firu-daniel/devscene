### Task 1 — Share the docs catalog section's heading from the flow host's records

**Goal:** Give the heading of a docs catalog run's section in the run summary one owner in `devscene_flow_host.records`, with the test of whether a summary holds a section, so the flow host and `devscene-run-report` read both from the same place.

**Where this task stops.** It defines the names only. Task 4 renders the section under the heading, and Task 6 asks `HEAD`'s summary whether it holds the section. `devscene-flow-host` may not import `devscene_run_report`, which is why the heading lives here.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/run_reports.py` — the heading and the test.
- `devscene-flow-host/tests/test_run_reports.py` — its cases.

**Work:**

- [ ] `run_reports.py`: add `DOCS_CATALOG_HEADING: Final = "## Docs catalog run"`, beside `run_summary_path`.
- [ ] `run_reports.py`: add `holds_section(text: str, heading: str) -> bool`, true when a line of `text`, split at `"\n"`, is exactly `heading`. A line that only starts with the heading does not count.
- [ ] `run_reports.py`: extend the module docstring's *"The rule:"* with both names: the heading is the docs catalog section's one spelling in Python, and its shell mirror is `cli/templates/scripts/lib/harness-run-lib.sh` → `HR_DOCS_SUMMARY_HEADING`, which Task 11 adds.
- [ ] `test_run_reports.py`: cover the heading's literal value, a text holding the line, one holding it as the last line with no final newline, one holding `## Docs catalog run 2` only, and an empty text.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_reports.py` passes.
- The heading's literal text appears once in the package's source, in `run_reports.py`.

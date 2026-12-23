### Task 4 — Render the docs catalog run's section

**Goal:** Turn a docs catalog run's facts into the text of its section, with every unreadable fact named in place and the rest whole.

**Depends on:** Task 1, which provides `DOCS_CATALOG_HEADING = "## Docs catalog run"` in `devscene_flow_host.records.run_reports`. Task 3, which provides in `devscene_run_report.records.docs_catalog_run` the frozen `DocsCatalogRun` with the fields `documents` (`CatalogDocuments(written, total, already)`), `needs_review` (`RegisterEntries(entries, gone, path)`), `parity_gaps` (`RegisterEntries` or `phase_ledger.NotEnabled`), `dispatch_additions` (`task_run_review.DispatchAdditions`) and `delivery` (`task_run_review.Delivery`), each of them possibly `phase_ledger.Unreadable`.

**Where this task stops.** The renderer is pure. Task 5 appends its text with the existing `render/run_summary.py` → `append_section`, which takes out machine paths and leaves earlier bytes as they are.

### Targets

- `devscene-run-report/src/devscene_run_report/render/docs_catalog.py` (new) — `render_docs_catalog_section`.
- `devscene-run-report/src/devscene_run_report/render/summary_templates/docs_catalog.md` (new) — its template.
- `devscene-run-report/src/devscene_run_report/render/run_summary.py` — `_unpushed` made public as `unpushed_text`, its text unchanged.
- `devscene-run-report/tests/test_docs_catalog_section.py` (new) — the literal expected sections.

**Work:**

- [ ] `docs_catalog.md`, with one blank line between its parts: `{heading}`; `**Outcome:** {outcome}`; `### Results`, then the three lines `- **Documents:** {documents}`, `- **Needs review:** {needs_review}` and `- **Parity gaps:** {parity_gaps}`; `{dispatch_additions}`; `### Owed before branch merge`; `{owed_before}`.
- [ ] `render_docs_catalog_section(run: DocsCatalogRun, *, branch: str) -> str` fills it through `summary_template` and `fill_template`, every value and list item one line:
  - `outcome`: `outcome_line` over `LedgerOutcome(ready=True, unresolved=())` and the delivery, so it reads `ready for review — <n> commit(s) on <branch> ahead of …`. No section is rendered for an unfinished run.
  - `documents`: `<written> of <total> checklist entries written`, then `; <already> already ticked before this run` when that is above 0.
  - `needs_review` and `parity_gaps`: `<n> recorded → <path>`, or `none recorded`, then `; <gone> more recorded and no longer in the file` when that is above 0. Parity off reads ``not enabled (authority: `phases.parity` is not `true` in devscene.config.json)``, never a count.
  - `dispatch_additions`: `dispatch_additions_line`.
  - `owed_before`: `- **Documents that need a person's review:**` with one `  - <entry>` per needs-review entry, or `none` on the same line; then `- **Unpushed commits:** ` and `unpushed_text`.
  - every `Unreadable`: `unreadable_text`, in each line that uses the fact.
- [ ] Cover, each as one literal section: a run with everything recorded; parity off; nothing recorded; entries no longer in a register; an entry whose text holds a newline or a `{`; each fact unreadable alone; and every fact unreadable.

**Verification:**

- `bash scripts/python-service.sh --package devscene-run-report test tests/test_docs_catalog_section.py` passes.
- In `run_summary.py` only the function's name and its one call changed, so the task run's and a round's wording stays as it was.
- The section's first line is the heading, and its `**Outcome:** ` line is the first line opening so: other readers find the section and its outcome by them.

### Task 3 — Read a docs catalog run's facts

**Goal:** Read every fact a docs catalog run's Done summary reports from files, and refuse to read any while the run is not finished.

**Depends on:** Task 2, which provides, in `devscene_run_report.records.docs_catalog_scope`: `CatalogScope(repo_root, config, branch)` with `commits`, `text_after(commit, rel)`, `text_before(commit, rel)` and `text_now(rel)`; and `added_lines(scope, rel, *, sectioned=False)`, whose `AddedLines` has `held` (a tuple of lines) and `gone` (a count).

**Where this task stops.** It returns frozen values. Task 4 words them.

### Targets

- `devscene-run-report/src/devscene_run_report/records/docs_catalog_run.py` (new) — the readers.
- `devscene-run-report/tests/test_docs_catalog_run.py` (new) — their cases.

**Work:**

- [ ] `require_finished_checklist(repo_root, config, branch) -> None` raises a `RecordError` with a one-line cause, checked in this order: `phases.docs` is not `true`; the checklist (`branch_artifacts.DOCS_CHECKLIST`) is not committed at `HEAD`; `HEAD`'s holds no entry; an entry is open, in `HEAD`'s text or in the copy on disk, naming the first open one by its key. Entries are read with `devscene_flow_host.records.docs_checklist` → `checklist_entries` and `checklist_text`. A checklist missing on disk is judged by `HEAD`'s alone.
- [ ] `read_docs_catalog_run(repo_root, config, branch) -> DocsCatalogRun`, a frozen dataclass of five fields, each filled through `phase_ledger.guarded` from its own sources only: `documents`, `needs_review`, `parity_gaps`, `dispatch_additions` and `delivery`. A source that raises makes that field alone `Unreadable`, a branch with no checklist commit included.
  - `documents` is `CatalogDocuments(written, total, already)`: `total` is the entries of `HEAD`'s checklist; `written` those an own commit ticked, meaning the entry with that key is ticked after the commit and, before it, was open, or was absent while the commit's paths name the entry's document; `already` is the rest.
  - `needs_review` is `RegisterEntries(entries, gone, path)` over `DOCS_NEEDS_REVIEW`, each entry an added line without its leading `- `.
  - `parity_gaps` is `phase_ledger.NotEnabled("parity")` unless `config.phases["parity"]` is `True`, and then `RegisterEntries` over `DOCS_PARITY_GAPS`, read with `sectioned=True`, counting only lines starting `- ` or `* `.
  - `dispatch_additions` is `task_run_review.DispatchAdditions`: the count of lines of `HEAD`'s `<state_dir>/dispatch_additions/<branch>.md` starting `## [docs · `, with the path only when there is one or more. The docs loop's heartbeat opens so (`plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Per-entry loop`), and no other flow's does.
  - `delivery` is `task_run_review.read_delivery`'s.
- [ ] Name, in the docstring, the writer of each line form read, and that no bash reader of them exists except the checklist's box form.
- [ ] Cases: each cause of `require_finished_checklist`, with its exact message; a run over several launches; an entry ticked before the run started; a run whose first commit adds the checklist with its first document; parity off, on with none, and on with gaps; a task run's dispatch-additions block left out; and, for each field, that field `Unreadable` while the others stay whole.

**Deviations from plan:**

- `records/docs_catalog_scope.py` is edited too: `added_lines` takes an optional `starting` tuple. `AddedLines.gone` is a bare count, so the parity gaps' "only lines starting `- ` or `* `" could not be applied to it from outside. With no `starting` given, its results are unchanged.
- **Assumption:** a parity gap's entry is given without its `- ` or `* ` marker, as a needs-review entry is without its `- `; reversible, since the section prints only the count.

**Verification:**

- `bash scripts/python-service.sh --package devscene-run-report test tests/test_docs_catalog_run.py` passes, with every expected value a literal.
- With `phases.parity` off, `parity_gaps` is `NotEnabled` even where the register file holds lines.
### Task 5 — Add the `write-docs` verb

**Goal:** Let one command write a docs catalog run's section, once, for whoever finishes the run.

**Depends on:** Task 1 (`devscene_flow_host.records.run_reports` → `DOCS_CATALOG_HEADING`), Task 3 (`devscene_run_report.records.docs_catalog_run` → `require_finished_checklist(repo_root, config, branch)`, which raises a `RecordError`, and `read_docs_catalog_run(repo_root, config, branch)`) and Task 4 (`devscene_run_report.render.docs_catalog` → `render_docs_catalog_section(run, *, branch)`).

**What the callers rely on.** The run driver (Task 6) and the engine session (Task 15) both call `run-summary.sh write-docs <branch>` and commit the file themselves. The command never commits.

### Targets

- `devscene-run-report/src/devscene_run_report/commands/run_summary.py` — the verb.
- `devscene-run-report/tests/test_docs_catalog_command.py` (new) — its cases.
- `devscene-run-report/tests/test_run_summary_command.py` — the usage text only.
- `devscene-run-report/tests/test_review_round_command.py` — the usage text only.
- `devscene-run-report/README.md` — the verb, the section and the usage refusal.

**Work:**

- [ ] `run_summary.py`: add `WRITE_DOCS_VERB = "write-docs"` to `_VERBS` and `USAGE`. It reads the configuration, calls `require_finished_checklist`, reads and renders the facts, and appends the section through `append_section` under `DOCS_CATALOG_HEADING`. It prints `written: <path>` or `unchanged: <path>`, then the section, as `write` does.
- [ ] A run that is not finished, and `phases.docs` not `true`, are exit `2` with one `run-summary: <cause>` line, and no file is created or changed. Every other unreadable source is a line in the section, exit `0`. State both in the module docstring's *"The rule:"*, and update its list of who commits the summary.
- [ ] `test_docs_catalog_command.py`, over a repository planted as `tests/test_review_round_command.py` → `_repo` plants one: a branch whose registers hold another branch's lines and a task run's docs lines, and whose run took three launches, giving this run's figures alone; a file holding a task run's and a round's section kept byte for byte as a prefix; no file yet; a second call answering `unchanged:` with the same section and the same bytes; a reason holding the machine's path, absent from the file; each refusal, leaving the disk as it was; and one unreadable register.
- [ ] The two suites that spell the whole usage line take the new `USAGE` text and no other edit: `tests/test_run_summary_command.py` → `test_report_is_refused_with_the_usage_line`, and `tests/test_review_round_command.py` → `_USAGE_LINE`.
- [ ] `README.md`: `## What it is` and `## The command line` gain the verb: what it writes, that it refuses while an entry is open or the docs phase is off, and that its section is written once. The exit table's usage row says "the four above".

**Verification:**

- `bash scripts/python-service.sh --package devscene-run-report test tests/test_docs_catalog_command.py` passes, and so do `tests/test_run_summary_command.py` and `tests/test_review_round_command.py`, each with only its usage text edited.
- The code paths of `write`, `write-round` and `put-back` are unchanged.
- After every refusal case, the tree is byte-identical and `run_summaries/` was not created.

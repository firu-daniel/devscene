### Task 16 — Prove the run summary's docs line for a list the driver worked through

**Goal:** Hold the summary's docs line to written, skipped and open targets over a list as the run driver leaves it.

**Why tests only.** The reader, `devscene_flow_host.records.docs_targets` → `read_docs_targets`, and the wording in `render/run_summary.py` → `_docs` already tell the three apart. What is missing is proof over the entries only the driver's phase produces. If a case fails, the fix belongs in this task when it is in this package, and is a blocker to report when it is in the reader.

**Depends on:** Task 6, which fixes those entries' text: a missed document, the index entry, and a skipped entry with its cause.

### Targets

- `devscene-run-report/tests/test_task_run_phases.py`
- `devscene-run-report/tests/test_run_summary.py`

**Work:**

- [ ] `test_task_run_phases.py`: beside the two driver lists there, commit this one for `feat_docs` and read it as two written, two skipped with their causes, and one open:

  ```
  # Documentation targets — feat_docs

  ## Survey — task
  - surveyed: 0123456789abcdef0123456789abcdef01234567
  - result: targets
  - [x] `guide` · new · docs/guide.md
    - reason: a new command
    - hints: the command's flags
  - [-] `setup` · update · docs/setup.md
    - reason: a flag was renamed
    - hints:
    - cause: commit refused — the branch moved
  - [ ] `flags` · update · docs/flags.md
    - reason: reported as missed by the review of guide
    - hints:
  - [-] `limits` · update · none
    - reason: reported as missed by the review of guide
    - hints:
    - cause: no single document named limits
  - [x] `index` · update · docs/INDEX.md
    - reason: documents written in this section
    - hints:
  ```
- [ ] `test_run_summary.py`: the rendered docs line for those values, as a literal naming both skipped targets with their causes and the one left open.

**Verification:**

- `bash scripts/python-service.sh --package devscene-run-report test tests/test_task_run_phases.py` passes.
- `bash scripts/python-service.sh --package devscene-run-report test tests/test_run_summary.py` passes.

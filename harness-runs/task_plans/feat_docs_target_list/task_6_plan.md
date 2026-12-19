### Task 6 — Carry the artifact kind into the self-adopted scripts and record the list's readers

**Goal:** Keep this repository's own copies of the harness files equal to the templates, and tell a maintainer which files a change to the target list's format reaches.

**Depends on:**

- Task 1, which added the `docs-targets` kind to `cli/templates/scripts/lib/unit-commit-lib.sh` and edited `cli/templates/state-dir/flow_progress/README.md`.
- Task 2, which made `plugin/instructions/docs_phase_instructions.md` the owner of the list `<state_dir>/docs_catalog/<branch>_doc_targets.md`.
- Task 4, which added `DOCS_TARGETS` to `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py`.
- Task 5, which added the reader `devscene-run-report/src/devscene_run_report/records/docs_targets.py` → `read_docs_targets`.

**Constraint:** do not edit `.claude/context/conventions.md`. Its list of fixed commit subjects will lack `chore: Record docs targets for <branch>`; the plan reports that for a supervised edit.

### Targets

- `scripts/lib/unit-commit-lib.sh`
- `harness-runs/flow_progress/README.md`
- `docs/instruction-files.md`

**Work:**

- [ ] `scripts/lib/unit-commit-lib.sh`: make the same edit as the template, so the two files are byte-identical.
- [ ] `harness-runs/flow_progress/README.md`: make the same edit as its template, so the two files are byte-identical. `harness-runs/` has no `docs_catalog/` directory, because the docs phase is off here; do not create one.
- [ ] `docs/instruction-files.md` → `## 4. The ledger and the pause protocol`: add a `### The docs target list` subsection, after `### Creating, flipping and checking the ledger`. State that:
  - `docs_phase_instructions.md` owns the format;
  - a change to the format also reaches `docs_targets.py` and its tests, and a change to the path reaches `DOCS_TARGETS` and `ucl_artifact`'s `docs-targets` row in both copies of the library;
  - the user-review engine has no docs ledger entry, so there the list alone holds the phase's progress;
  - the section heading names the run because one file serves every run on the branch.

**Verification:**

- `diff cli/templates/scripts/lib/unit-commit-lib.sh scripts/lib/unit-commit-lib.sh` and `diff cli/templates/state-dir/flow_progress/README.md harness-runs/flow_progress/README.md` each print nothing.
- Every path and symbol the new subsection names exists.
- Each command in the story index's `## Scope register` is run again, and every file it prints has a row there.

**Deviations from plan:**

- The new subsection also names `cli/templates/state-dir/docs_catalog/README.md` among the files a format change reaches. The plan's list omits it, but that README describes the list's sections and marks (Task 1), so a format change would leave it wrong.

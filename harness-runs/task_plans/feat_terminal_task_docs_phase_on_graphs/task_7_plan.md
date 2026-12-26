### Task 7 — Carry the planted task run on to the docs phase

**Goal:** The planted run that the end-to-end suites share can take a task run through its documentation phase on both routes.

**Depends on:** Task 6: with `phases.docs` on, a typed run goes on from the gates to the docs phase and ends in `next: Ds`; with it off, `Dd` is `[-]` and the run ends in `next: Ds` with nothing handed out.

**Where this task stops.** It gives the support code. Tasks 8, 9 and 10 write the cases. The older suites plant the phase off, so none of their expectations moves.

### Targets

- `devscene-flow-host/tests/task_planning_run.py`
- `devscene-flow-host/tests/terminal_docs_run.py` (only where the stand-in session needs it)
- `devscene-flow-host/tests/test_task_planning_run.py`

**Work:**

- [ ] `TaskPlanningRun` takes `docs`, false by default. With it on: `phases.docs` is `true`, `docs.root` is `docs`, a `main` holds two documents and, on request, `docs/INDEX.md`, and the branch carries a source change that needs a survey. `commit_gates` plants a branch with every entry up to `G` ticked and `Dd` open, as `commit_reviews` does up to `C2f`.
- [ ] The commit wrapper takes `--artifact docs-targets` and `--artifact docs-document` with their `--path` arguments, with subjects and paths from the real `unit-commit-lib.sh`, and skips a record that does not exist. `kill_at_commit` takes a document by its path, the list's commit by its number, and the tick of `Dd`. A new switch refuses the next `n` commits of one kind, for the phase's second try.
- [ ] Agent answers: a survey with targets, with none and with a blocker; a writer and a reviser that write their document; a reviewer that passes, fails with a findings file, and names a missed document; an agent that reports the phase off. Reuse `docs_drive_run.py`'s builders where their form fits.
- [ ] `drive(until="Dd")`, and `outcome_of` with the target list, the documents, the register and the review files. The survey's commands and the list name full commit ids, which differ between two planted runs: `outcome_of` writes each as the place of its commit on the branch.

**Verification:**

- `test_task_planning_run.py`: each new wrapper form against the real library's subject and paths; a kill before a document's commit and after it; a refusal that lets the third call through; two runs planted at different places, driven headless with the same answers, with equal outcomes; one changed byte in a document making them differ.
- The module docstring states each new form, as it does for the older ones.

**Deviations from plan:**

- `terminal_docs_run.py` is unchanged: the stand-in session needed nothing new.
- Two changes to the wrapper the Work does not list, which Task 8 needs. With `hold_pushes`, a docs commit or a ledger tick asked for with `--push` answers `pushed: held`, since the docs phase learns of a held push from that line alone. `stops_after` also ends at a skipped entry, since a headless run whose docs phase is answered as off leaves `Dd` at `[-]` and would go on past it.
- **Assumption:** `TaskPlanningRun` also takes `changed`, the source files the branch changes, so that Task 8 can plant a branch that needs no survey. It is a test-support argument with a default, so it can be renamed or dropped.
- **Assumption:** the target list's commit is numbered by how many such commits the branch already has, not by calls, so a refused commit asked for again keeps its number. Only test support reads it.

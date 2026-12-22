### Task 7 — Read a round's assumptions, dispositions, reviewer observations and delivery

**Goal:** Read what a person must check after a round: what was assumed, what was closed without a fix, what the reviewers noted without blocking, what was added to dispatches, and what is not pushed.

**Depends on:**

- Task 1: `REVIEW_FIX_PLAN` and `FIX_ITEM_REVIEWS` in `devscene_flow_host.records.branch_artifacts`, and `round_unit_commits` keeping `User review finding`, `Test fix` and `QA finding` commits.
- Task 4: `guarded` and `read_text` in `records/phase_ledger.py`; `read_delivery(repo_root, default_branch, branch) -> Delivery` and `assumption_lines(text) -> tuple[str, ...]` in `records/task_run_review.py`.
- Task 5: `RoundScope` (`commits`, `paths`) and `added_headings(scope, rel, prefix)` in `records/review_round_scope.py`.

**Where this task stops.** It returns values; Task 8 words them. A round has no manual setup and no conventions-document report, so neither is read.

### Targets

- `devscene-run-report/src/devscene_run_report/records/review_round_review.py` (new)
- `devscene-run-report/tests/test_review_round_review.py` (new)

**Work:**

- [ ] `read_review_round_review(scope: RoundScope, config) -> ReviewRoundReview`, a frozen dataclass whose fields are each read through `guarded`. Reuse `Disposition`, `DispatchAdditions`, `Delivery` and `assumption_lines` from `task_run_review.py`.
- [ ] `assumptions: tuple[UnitAssumptions, ...]`, each a `unit` text and its `lines`. First the round's fixes, `Finding <K>`, from `finding_<K>.md` in the fix plan's folder; then its test fixes, `Gate round <j>, Finding <K>`, from the same file names in `test_fix_findings_dir(…, review_gate_key(number), j)` for each of the round's indices. Order by number, not by text. A unit with none is left out. A missing test-fix folder is a `RecordError`, because its index says it exists; a fix-plan folder may be missing only when the fix plan lists no finding.
- [ ] `dispositions`: `round_unit_commits(scope.commits)` with a `disposition` that is not an already-passing one, in commit order.
- [ ] `reviewer_observations: tuple[str, ...]`: the repo-relative paths under `FIX_ITEM_REVIEWS` shaped `item_<K>/review_<i>.md` that `HEAD` holds, that a round commit changed, and that hold a line opening `## Should Fix` or `## Nice to Have`, sorted. The folder serves every round, so the `scope.paths` test is what keeps an earlier round's files out.
- [ ] `dispatch_additions`: `added_headings` with `## ` over the record, its path only when the count is above 0. `delivery`: `read_delivery`. Tests: each field on a branch with a task run and an earlier round, holding the same finding numbers and different texts; `Finding 10` after `Finding 2`; a review file an earlier round wrote and this round did not touch, left out; a QA fix closed without a fix, listed; each source broken alone.

**Verification:**

- `records/task_run_review.py` and `tests/test_task_run_review.py` have no diff.
- The docstring names each line form's writer: `plugin/agents/layer-implementer.md` → **Ask or assume.**, `plugin/instructions/review_files.md` and `plugin/instructions/dispatch_discipline_instructions.md`.
- The new test file passes.

**Deviations from plan:**

- **Assumption:** the plan does not say whether the finding files and the fix-plan index behind a missing folder are read on disk or at `HEAD`; they are read on disk, as `task_run_review.py` reads the per-task files and `list_fix_plan_indices` lists the indices. Reversible: only `_assumptions` and `_folder_assumptions` read them.

### Task 7 — Give a blocked interactive test's recorded cause

**Goal:** The QA line of a task run's section and of a user-review round's gives each blocked test's recorded cause. It says that no cause is recorded only when no committed file holds one.

**Depends on:**

- **Task 4**, which adds `devscene_flow_host.records.blocked_tests`: `blocked_problem(test: int, review_round: int | None) -> str`, the heading text of the observation about a blocked test, without `## `; and `listed_causes(text: str) -> Mapping[int, str]`, the causes in a merged index's text by test number, a test with an empty cause left out.
- **Task 6**, which edits the `qa` methods of `task_run_phases.py` and `review_round_phases.py`. This task changes only what they give as `blocked`.

**Where a cause is looked for.** Only files as `HEAD` holds them count. The first that has one wins:

1. the merged indices of the run's own test rounds, the newest first;
2. in `<state_dir>/improvement_observations/<branch>.md`, the last entry headed `## ` and `blocked_problem(test, <round>)`, with `None` for a task run; its `- **evidence:** ` line is the cause;
3. for a user-review round only, the same two places for the rest of the branch: every other merged index, newest first, then the entry of the task run.

A failed round's list has the cause of that round. A test blocked only in a round that passed is in the observations alone, since such a round writes no list.

### Targets

- `devscene-run-report/src/devscene_run_report/records/blocked_causes.py` (new)
- `devscene-run-report/src/devscene_run_report/records/task_run_phases.py`
- `devscene-run-report/src/devscene_run_report/records/review_round_phases.py`
- `devscene-run-report/src/devscene_run_report/render/run_summary.py`
- `devscene-run-report/tests/test_blocked_causes.py` (new)
- `devscene-run-report/tests/test_task_run_phases.py`
- `devscene-run-report/tests/test_review_round_phases.py`
- `devscene-run-report/tests/test_run_summary.py`
- `devscene-run-report/tests/test_review_round_section.py`

**Work:**

- [ ] `blocked_causes.py`: a frozen `BlockedTest(test: int, cause: str | Unreadable | None)` and `read_blocked_tests(repo_root, state_dir, branch, tests, *, own_indices, other_indices=(), review_round=None) -> tuple[BlockedTest, ...]`, in the order of `tests`, the index paths given newest first. A blank evidence line counts as no cause. A file that cannot be read is passed over when another gives the cause; when none does, the cause is that file's `Unreadable`, never `None`, and the rest of the QA line stays whole. Read the evidence prefix from one place: move `EVIDENCE_PREFIX` out of `review_round_phases.py` to `records/review_round_scope.py`, beside `ENTRY_HEADING`, and import it in both. The docstring names each form's writer.
- [ ] `task_run_phases.py` and `review_round_phases.py`: `QaPassed.blocked` becomes `tuple[BlockedTest, ...]`. `blocked_tests` still gives the open tests' numbers. For a round, the own indices are those of the folders its commits changed, and the others are the branch's remaining ones. Drop from both docstrings' *"Deliberately not covered"* that no artifact records a blocked test's cause.
- [ ] `run_summary.py` → `qa_line`: `Test <T> — <cause>`; `unreadable_text` for an `Unreadable`; and today's text, `cause not recorded in any artifact; it is in the run log`, for `None` alone. Flatten the whole line with `one_line`.
- [ ] Tests. `test_blocked_causes.py`: a cause from a merged index, from the newest of two, from the observations, and from neither; the later of two entries for the same heading; a round's own entry chosen over the task run's; a round falling back to the task run's; an uncommitted observations file, which counts as none; and an observations file that is not UTF-8, with and without a merged index that names the test. The two phase suites: one blocked test with its cause from each place. The two rendering suites: the three forms of a cause in one line, literally.

**Verification:**

- The five test files pass. The phase cases fail while `blocked` carries numbers alone.
- With test 5 blocked and `HEAD` holding ` Blocked: Test 5 — no test account is configured` in `qa_review_0.md`, the QA line ends `; 1 test(s) blocked — Test 5 — no test account is configured`.
- `bash scripts/python-service.sh --package devscene-run-report lint` reports nothing.

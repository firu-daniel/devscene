### Task 26 — Drive the architecture and parity reviews end to end on every verdict

**Goal:** Drives of the run driver with stubbed agents show each outcome the task prompt lists for the two reviews: only-advisory findings are fixed, a clean review closes the phase, and a stopped or killed drive resumes correctly.

**Depends on:** Tasks 19, 20, 22 and 23 (the host) and Task 24 — a reviewer whose prompt carries `index_path:` saves a clean index there on `PASS`, and takes its findings index from the entry's `writes` on `FAIL`.

### Targets

- `devscene-flow-host/tests/test_engine_run.py` — its `# --- The review rows` section, and the fixtures that section uses.

**Work:**

- [ ] **Only advisory findings.** For each of the two reviews, parametrized over the row: a `FAIL` with `must_fix_count` `0` and an index listing one Should Fix and one Nice to Have. Assert the index commit carries the `*g` tick, each finding has its own `review_item` commit in readiness order, the `*f` entry ticks after both, and the drive hands off past the row.
- [ ] **A clean review.** The architecture-pass case and the parity-then-architecture case now expect, per review, one commit holding the index and the `*g` tick, then the `*f` flip. Assert the index is tracked, no `layer-implementer` was called, no question file exists, and the next row runs. Parity off still resolves its row with nothing run.
- [ ] **Stopped after the clean review's commit.** Plant `STOP` from the narrator on the line `… committed with A2g ticked: …`; the drive ends `stop`. Remove it and drive again: the reviewer is not called a second time, no implementer is called, `A2f` ticks and the drive hands off. This replaces `test_a_resume_with_a2g_ticked_and_no_index_runs_no_session_and_ticks_a2f`.
- [ ] **Killed before the commit.** With `A2g` open, plant an uncommitted index listing a finding, and its finding file. Drive with a reviewer that passes clean: the reviewer runs, the committed index is its own, and no implementer is called.
- [ ] **Stopped mid fix loop.** A review with two findings; plant `STOP` on the first finding's commit line. The next drive calls no reviewer, its first implementer prompt names finding 2, and the phase closes.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py` passes.
- The reviewer-blocker case passes with its meaning unchanged.
- Every expected value is a literal written from this file, and no case asserts a duration.

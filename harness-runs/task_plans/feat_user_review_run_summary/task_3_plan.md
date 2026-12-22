### Task 3 — Keep a summary an interrupted session left from parking the round's relaunch

**Goal:** When an engine session dies after it wrote the round's section and before it committed it, the relaunched round's working tree check leaves the run summary file out, so the round continues at `R5` instead of parking.

**Depends on:** Task 1, which adds `ROUND_COMPLETE_ENTRY` (`R5`) to `records/ledger.py`, and Task 2, whose new modules this task's README edit names.

**Background.** On the `user_review` engine the setup row checks the working tree on every launch, and a modified tracked file parks the round. `host/engine_run.py` → `_left_by_an_earlier_drive` already leaves out what an interrupted step may have left, ending with `host/review_digest_run.py` → `unfinished_digest_paths`. The engine session writes the section between the round's last closing step, `R5c`, and the commit that ticks `R5` (Task 13). The driver itself never writes a round's section.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/open_round_summary.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_open_round_summary.py` (new)
- `devscene-flow-host/tests/test_user_review_digest_interruptions.py`
- `devscene-flow-host/README.md`

**Work:**

- [ ] `open_round_summary.py`: `unfinished_summary_paths(repo_root, state_dir, branch) -> tuple[str, ...]` is the repo-relative path of `records/run_reports.py` → `run_summary_path` while the ledger at `HEAD` has `REVIEW_DIGEST_ENTRY` resolved and `ROUND_COMPLETE_ENTRY` open, and `()` otherwise, a `HEAD` with no ledger included. A `RecordError` propagates. The docstring states the cost: in that window a person's uncommitted edit of the file cannot be told from the session's own.
- [ ] `engine_run.py`: `_left_by_an_earlier_drive` returns these paths where the digest's are `()`, with no fix unfinished. Extend step 3 of the module docstring in the form its neighbours use.
- [ ] Tests. In the new file: the path in the window; `()` with `R5c` open, with `R5` resolved, and with no ledger at `HEAD`. In the interruptions suite, two whole-drive cases: a tracked summary modified in the window does not park and its bytes are unchanged after the drive; the same modification with `R5` resolved, on the next round's launch, still parks and the question names the file.
- [ ] `README.md`: name `host/open_round_summary.py` in the `host` row of `## The layers`, name `records/digest_keys.py` and `records/statistics_failures.py` in the `records` row, and say in the round digest row's **What an interrupted drive left.** what is left out once `R5c` is resolved and `R5` is open.

**Verification:**

- The two edited or new test files pass, and no existing case in the interruptions suite is changed.
- Each README sentence names a symbol that exists: grep each.

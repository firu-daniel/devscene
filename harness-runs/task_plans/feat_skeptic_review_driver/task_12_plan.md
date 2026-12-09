### Task 12 — Remove an untracked review index before an answer re-dispatch too

**Goal:** `host/loop_run.py` → `run_entry_loop` runs `host/stale_review.py` → `clear_stale_review` before a `StartLoop(ANSWER_NODE)`, as it does before a `StartLoop(GENERATE_NODE)`, on every row with a generator.

**Why.** The decided rule is that, before a generating dispatch, the index and its findings folder are removed only when git does not track them. On the skeptic's `PASS`-with-questions route the answer re-dispatch *is* a generating dispatch: no index was ever committed, and the answer may write one (`plugin/agents/skeptic-reviewer.md` → *"When no index exists, because your earlier return was `PASS`, create the findings folder and write the index only if an answer adds a finding"*). An answer drive killed after the skeptic wrote that index but before its commit leaves an untracked index behind — `restore-run-copy.sh` leaves `<stateDir>/` alone — and the next drive's answer dispatch would read it as its own. On Phase B, and on the skeptic's `FAIL` route, the index and its folder are tracked by the time of any answer entry, so the removal is a no-op there: `clear_stale_review` never touches a tracked path.

**Why this is safe for the answer.** The pending answer lives under `<state_dir>/clarifications/<branch>/`, never in the index or its findings folder; `clear_stale_review` removes only those two paths (`host/stale_review.py` → *"nor any path but these two"*). The docstring sentence *"No other entry removes anything: an `answer` entry's pending answer is the only copy of the user's ruling"* is therefore restated, not dropped: an answer entry also removes only an untracked index and findings folder, and the ruling it carries is untouched.

**Where this task stops.** These belong to other tasks; do not edit their files:
- `clear_stale_review` itself, which is unchanged;
- `_held`: Task 11; the end-to-end drive: Task 13.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_run.py` — the `clear_stale_review` call site and the module docstring's step 5
- `devscene-flow-host/tests/test_loop_run.py`

**Work:**

- [ ] `loop_run.py`: run `clear_stale_review` when the row has a generator and the entry is `StartLoop` at `GENERATE_NODE` or `ANSWER_NODE`, before `start_run`, with the drive's narrator. Import `ANSWER_NODE` from `host/entry_loop.py`.
- [ ] Same file: restate step 5 of the module docstring as above — the two entries that remove, why an answer entry may, and that a `ContinueLoop` or a `StartLoop` at `pick` or `meta_flip` removes nothing.
- [ ] `test_loop_run.py`: beside `test_a_meta_drive_removes_an_untracked_index_and_its_folder_before_generate`, a case where a drive enters at `answer` (a planted answered `Review park:` pair, the generating entry open, no committed index) with an untracked index and findings folder planted: both are removed before the answer dispatch, and the narrated lines are `<row>: removed <path>, which git does not track, before <label>'s dispatch`. A second case with the index committed: it is kept and nothing is narrated.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_run.py` passes, both new cases included.

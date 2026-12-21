### Task 8 — Name the files an unfinished Run gates step of a round left

**Goal:** Tell the next launch which paths an interrupted Run gates drive of the active round may have left modified, so the setup row's working-tree check does not park on them.

**Depends on:** Task 2, which adds `USER_REVIEW_RUN_GATES_ENTRY` (`"RG"`) and `records/test_fix_plans.py` → `review_gate_key(number)`.

**Where this task stops.** It reads and returns paths; it restores, commits and parks nothing. Task 10 calls `unfinished_gate_paths` from `host/engine_run.py` → `_left_by_an_earlier_drive` and hands the result to the setup row, whose `check_tree` leaves out each path and everything under it (`host/setup_functions.py` → `_left_by_an_interrupted_drive`).

**Which files.** `check_tree` names modified **tracked** files only. A new test fix plan, its new findings and a new architecture review are untracked and never park. A writer in answer mode rewrites the round's committed index and findings, so a drive killed during it leaves tracked files modified, and so would a commit killed after its staging. The next drive resolves the round to the same arm from the committed text (`host/gate_rounds.py` → `resolve_gate_round`) and writes again over those files.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/open_review_gates.py` (new)
- `devscene-flow-host/tests/test_open_review_gates.py` (new)

**Work:**

- [ ] `unfinished_gate_paths(repo_root, state_dir, branch, number) -> tuple[str, ...]`: while `RG` is open in `HEAD`'s ledger (`read_committed_ledger_entries`), the round `j` that `resolve_gate_round(…, review_gate_key(number))` gives, as `test_fix_plan_path`, `test_fix_findings_dir` and `test_fix_review_folder` of `j`, in that order, the last two ending in `/`; otherwise `()`. A `RecordError` propagates.
- [ ] The docstring states the rule, and under **What cannot be told apart:** that while `RG` is open a person's uncommitted edit of the round's test fix plan does not park the launch either, and is written over by the next answer-mode writer. *"Deliberately not covered"*: restoring files, the ledger's own tick (`host/fix_item_entry.py` → `reopen_uncommitted_tick`), and the gate lane, which is untracked.
- [ ] `test_open_review_gates.py`: `RG` open with no index gives round 1's three paths; with round 1's index committed with an open entry, round 1's; with round 1 complete, round 2's; with `RG` ticked in `HEAD` and on disk, `()`; with `RG` ticked on disk only, the paths, since `HEAD` decides; a `task` index on the same branch changes nothing.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_open_review_gates.py` passes.
- No path the function returns lies outside `<stateDir>/test_fix_plans/` and `<stateDir>/test_fix_plan_reviews/`.

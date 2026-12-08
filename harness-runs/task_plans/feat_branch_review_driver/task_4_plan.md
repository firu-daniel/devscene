### Task 4 — Name the branch review row's ledger entries; `commit_review_file` takes `--extra` and no tick

**Goal:** Give the host the three ledger entries the branch review row owns, and the two commit forms it makes: B.3's review commit carrying `Bg` with the meta-review folder, and the same call with no tick before a question park.

**The contract, restated.** The task engine's ledger template (`plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`) carries `Bg.` (branch review generated and committed), `Bm.` (review-plan meta-review `PASS`) and `C.` (code-review findings fixed), in that order. B.3's call is `<commit_call> --unit review_plan_file --plan <code_review_path> --extra <review_plan_review_folder>` (`plugin/instructions/plan_orchestration_instructions_core.md` → `### B.3 Commit the review file`). The driver adds `--flip Bg` to it after the meta `PASS`. Before a review-question park it issues it with no `--flip`. `cli/templates/scripts/commit-on-branch.sh` already takes `--unit review_plan_file --plan <index> [--extra <dir>] [--flip <id>]`; no wrapper change is owed.

**Where this task stops.** It names constants and widens one call. These belong to later tasks:
- which function makes which call: Task 7 (`host/entry_loop.py` → `commit_review`, `commit_questions`, `flip_meta_entry`);
- the watcher's mirror of these entries: Task 5;
- the row that owns them: Tasks 15 and 19.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/tests/test_ledger.py`
- `devscene-flow-host/tests/test_commit_points.py`

**Work:**

- [ ] `records/ledger.py`: beside `ARCHITECTURE_REVIEW_ENTRIES`, add `BRANCH_REVIEW_ENTRIES: Final = ("Bg", "Bm")` — the branch review's generating entry, then its meta-review entry — and `CODE_REVIEW_ENTRY: Final = "C"`. Use those exact names: Task 5's watcher test reads them from this file's text. Each gets a one-line comment in the shape of its neighbours'.
- [ ] `host/commit_points.py` → `_FLIPPABLE_ENTRIES` gains `*BRANCH_REVIEW_ENTRIES` and `CODE_REVIEW_ENTRY`, so `flip_ledger_entry` ticks `Bm` and `C` alone.
- [ ] `commit_review_file(wrapper, worktree, *, plan, flip, extra=None)`: `flip` becomes `str | None`, and `None` passes no `--flip`. `extra`, when given, passes `--extra <extra>` after `--plan`, before `--flip`. It still never passes `--push` or `--id`. The argument order is `--repo <worktree> --unit review_plan_file --plan <plan> [--extra <extra>] [--flip <flip>]`. Restate the module docstring's `commit_review_file` and `flip_ledger_entry` bullets to match.
- [ ] Tests: in `tests/test_ledger.py`, the two constants' values, literal. In `tests/test_commit_points.py`:
  - the argument vector of `commit_review_file` with `extra` and no `flip`, and with both, each asserted literally against a planted fake wrapper, as the existing `commit_review_file` case does;
  - `flip_ledger_entry` ticking `Bm` and `C` in a planted ledger;
  - `landed_wrong_reason(result, flip=None)` on a commit carrying no `ledger_flipped:` line is `None`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_commit_points.py` and `… test tests/test_ledger.py` pass.
- The existing callers of `commit_review_file`, which pass `flip=<entry>` without `extra`, are unchanged and their cases still pass.

**Deviations from plan:**
- **Assumption:** `flip_ledger_entry`'s `ValueError` message lists the accepted ids, so widening `_FLIPPABLE_ENTRIES` changed it to `flip_ledger_entry takes P1, P2, P3, A, A1.5g, A1.5f, A2g, A2f, Bg, Bm or C, not '<entry>'`, and the two `tests/test_commit_points.py` cases asserting it were updated to match. The plan named no message; reversible by editing the one literal.
- The existing callers' cases (`tests/test_entry_loop.py` and other suites calling `commit_review_file` through `host/entry_loop.py`) were not run: they are test files this unit neither created nor edited, deferred to the Run gates phase. The unchanged call shape (`flip=` keyword, `extra` defaulting to `None`) is checked by the whole-tree `bash scripts/typecheck.sh`, which passed, and by `test_a_review_file_call_passes_plan_and_flip_and_no_push_or_id`, unchanged and passing.

# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 1 asks for test files its fix never edits, and for two tree guards** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_terminal_review_round_end_on_graphs_skeptic_review/finding_1.md`.
   Its `**Verification:**` line names six test files. The fix's step 5 edits only `tests/test_round_at_work.py` and `tests/test_terminal_round_starts.py`. It neither creates nor edits `tests/test_engine_run.py` or `tests/test_terminal_observations.py`. `tests/test_layers.py` and `tests/test_boundary.py` are registered tree guards (`devscene.config.json` → `treeGuards`), which no plan may name unless its unit edits them. The unit runs those two by itself, from its changed paths. The rule is `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, points 1, 4 and 7, which binds skeptic findings by name.
   **Class:** Wrong build
   **Failure:** If the implementer does the `**Verification:**` step "`… test --workers 5 tests/test_round_at_work.py tests/test_terminal_round_starts.py tests/test_engine_run.py tests/test_terminal_observations.py tests/test_layers.py tests/test_boundary.py`", then it runs two test files its unit neither created nor edited, which the test-run rule forbids.
   **Fix:** in `finding_1.md`, cut the test command to `bash scripts/python-service.sh --package devscene-flow-host test --workers 5 tests/test_round_at_work.py tests/test_terminal_round_starts.py`. Keep the `lint` and `typecheck` runs. If a case in `tests/test_engine_run.py` or `tests/test_terminal_observations.py` has to change, name that edit in step 5, and only then name the file in the command.

## Should Fix
1. **Finding 1's error handling does not cover the failure its own helper can raise** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_terminal_review_round_end_on_graphs_skeptic_review/finding_1.md`.
   Step 3 says to suppress an `OSError` at both places because "no run may fail over it". `note_round_ended` calls `_ledger_digest`, which reads through `committed_bytes`. A failed git call there raises `RecordError` (`devscene-flow-host/src/devscene_flow_host/records/git_tracked.py` → `_git`), and `RecordError` subclasses `Exception`, not `OSError` (`records/errors.py`). Such a failure would still end the run, headless ones included. Confirmed by reading, not by a run.
   **Fix:** in step 3 of `finding_1.md`, suppress `OSError` and `RecordError` at both places.

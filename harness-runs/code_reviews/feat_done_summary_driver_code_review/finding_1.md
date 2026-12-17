### 1. The run-complete step's docstring and its decision record say the `D` tick commit carries a summary left staged; the `ledger-flip` commit carries only the ledger

**File:** `devscene-flow-host/src/devscene_flow_host/host/run_complete_step.py` (module docstring, the `commit_run_summary` bullet) — "the tick's commit carries it"
**File:** `docs/flow-graph-walker.md` (`### Phase D — the run-complete row`) — "**A refused summary commit `HEAD` does not hold stays staged and rides the tick commit.**"

**Problem.** Both texts describe the same case: `commit_run_summary` hits a lasting ref lock (the wrapper's exit `4`, after `commit_artifact_retrying` stops retrying) on a branch whose `HEAD` holds no run summary yet. `_put_back_committed` returns `False`, so no extra wrapper call is made. The refused summary stays on disk and staged in the run copy's index, and the walk goes on to `tick`. Both texts then claim that the tick's commit picks the staged summary up:

- the docstring: "A summary `HEAD` does not hold stays on disk and staged, since no wrapper call can clear it, and the tick's commit carries it."
- the decision record: "**A refused summary commit `HEAD` does not hold stays staged and rides the tick commit.** … **Reason:** that is accepted, since the tick's commit then carries the summary the refused commit was meant to."

That is not what the wrapper does. `tick_run_complete` is `host/entry_ticks.py` → `tick_entry`, which calls `commit-on-branch.sh --artifact ledger-flip --entry D --push`. In `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`, the `ledger-flip` kind's path set is `UCL_PATHS=("$s/flow_progress/${branch}_progress.md")`, the ledger alone. The wrapper's own header (`cli/templates/scripts/commit-on-branch.sh`, **WHAT IT NEVER DOES.**) says it "never commits anything it was not given or, in a front-end form, did not derive (THE STAGE SET) — nothing the working copy had staged before is swept in."

So the tick commit lands without the summary. The summary stays staged and uncommitted after the drive ends. Nothing later in the drive commits the `run-summary` artifact, so the branch carries no committed run summary. The staged entry also makes `refresh-branch.sh`'s check (`diff-index --cached --quiet "$old_tip"`) report "uncommitted tracked changes" until someone clears it. That leftover is the same one the clarification-digest step already accepts in its own docstring (`host/clarification_digest_step.py`: "a digest `HEAD` does not hold stays staged, since no wrapper call can clear it"), so the behaviour is not graded here. What is wrong is the stated outcome, and the decision of record's stated reason for accepting it.

Not executed: this was confirmed by reading `ucl_artifact`'s `ledger-flip` row, the wrapper's header and `refresh-branch.sh`'s dirty-tree check, not by a probe. Reproducing a lasting ref lock against the real wrapper was out of reach. The step suite (`devscene-flow-host/tests/test_run_complete_step.py`) uses a fake wrapper and does not cover this case.

**Fix.** Make both texts state the real outcome, the way the clarification-digest step states its own. Change no code.

1. In `devscene-flow-host/src/devscene_flow_host/host/run_complete_step.py`, module docstring, `commit_run_summary` bullet, replace the sentence

   > A summary `HEAD` does not hold stays on disk and staged, since no wrapper call can clear it, and the tick's commit carries it.

   with the sentence

   > A summary `HEAD` does not hold stays on disk and staged, since no wrapper call can clear it; the tick's `ledger-flip` commit carries the ledger alone, so that summary stays uncommitted.

   The sentence currently runs across three docstring lines, starting at "restored bytes. A" and ending at "the tick's commit carries it.". Keep the two-space continuation indent and re-wrap the bullet so no line exceeds 100 characters (`ruff` `line-length = 100`).

2. In `docs/flow-graph-walker.md` → `### Phase D — the run-complete row`, replace the whole bullet that opens "**A refused summary commit `HEAD` does not hold stays staged and rides the tick commit.**" with:

   ```
   - **A refused summary commit `HEAD` does not hold stays staged and uncommitted.** A refused summary is put back to its bytes at `HEAD` and, after a ref lock, staged again; a summary `HEAD` does not hold has no bytes to go back to, and no wrapper call can clear it from the index. The tick's `ledger-flip` commit carries the ledger alone (`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`), so that summary is not committed (`host/run_complete_step.py` → `RunCompleteFunctions`). **Reason:** writing and committing the summary is best-effort, and the clarification-digest step accepts the same leftover (`host/clarification_digest_step.py`).
   ```

No test file changes, so the fix runs no test. Run the package's lint for the re-wrapped docstring: `bash scripts/python-service.sh --package devscene-flow-host lint`.

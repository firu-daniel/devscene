### 1. The missing-prompt park tells a local run to drop the prompt into the inbox, which the watcher refuses while that run is parked

**File:** `devscene-flow-host/src/devscene_flow_host/host/setup_run.py` (`MISSING_PROMPT_BODY`) — "drop it into the main checkout's `{state_dir}/autonomous_inbox/`"
**Class:** Broken contract
**Failure:** If a person answers a local run's `task_setup check_task_prompt` park by doing what its body says (dropping `<branch>_task_prompt.md` into the main checkout's `<state_dir>/autonomous_inbox/`), then the watcher archives the drop as `rejected_<ts>_<branch>_task_prompt.md`, and the answered park re-runs `check_task_prompt` against a run copy that still has no prompt, so the run parks again on the same question.

**The problem.** `run_setup` writes this park only after the drive has stopped, and the watcher records the driver's `stopped: park` as a `parked` run. For a branch whose record is `parked`, the watcher's inbox intake refuses a new drop. It archives the file and leaves the record unchanged (`cli/templates/scripts/autonomous-watcher.sh` → the block opening `# A PARKED run owns this branch's working copy`: `'$branch' has a parked run awaiting a clarification answer — rejecting '$fname'`, through `reject_preserving_status`; the header's REPRO `a guard` line says the same: *"with a `parked`, `paused` or `park_loop` record for that branch it is archived as rejected_<ts>_…"*). The watcher copies a prompt into a run copy only when it creates a run at intake, never when it resumes one, so the inbox can never deliver the prompt this park asks for. The body's first bullet therefore sends the person to a route the watcher refuses. That breaks the ledger rule `harness-runs/lessons.md` → `## Adopter-facing documentation` → *"A remedy never sends an adopter to a place the CLI refuses: derive the advice from the same predicate as the refusal."* The GitHub bullet is correct and stays as written.

Confirmed by reading `autonomous-watcher.sh`'s intake refusal and its REPRO header. This review did not run a watcher tick against a fixture.

**Fix.**

1. In `devscene-flow-host/src/devscene_flow_host/host/setup_run.py`, replace the local-run bullet of `MISSING_PROMPT_BODY` so the whole constant reads:

   ```python
   MISSING_PROMPT_BODY: Final = (
       "This run has no task prompt at `{path}`, so nothing can be planned.\n"
       "\n"
       "Supply it by the route this run was launched by:\n"
       "\n"
       "- **A local run.** The run's working copy is the one holding this question. Write the "
       "prompt there at `{path}` and commit it to `{branch}`, then answer. Do not drop it into "
       "the watcher's inbox: the watcher refuses a drop for a branch whose run is parked.\n"
       "- **A GitHub job.** The job checks out the branch, so the prompt reaches it only as a "
       "commit: commit it to `{branch}` at `{path}` and push.\n"
       "\n"
       "## Q1 — Has the task prompt been supplied?\n"
       "\n"
       "Answering re-runs the check; a prompt still missing parks again.\n"
   )
   ```

   In `_park`, drop the now-unused `state_dir=state_dir` argument from `MISSING_PROMPT_BODY.format(...)`, so it reads `MISSING_PROMPT_BODY.format(path=result.detail, branch=branch)`. The prompt must be committed, not just written: the planning row's drive start restores the run copy to its last commit (`host/drive_start.py` → `prepare_drive`), and that restore would remove an untracked prompt.

2. In `devscene-flow-host/tests/test_setup_run.py` → `test_a_missing_prompt_parks_once_raised_by_the_setup_node`, read the whole question text and add two assertions written from the contract above:

   ```python
   text = (root / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
   assert "autonomous_inbox" not in text
   assert "commit it to `feat_x`, then answer" in text
   ```

   That test file is the one this fix edits, so it is the only test file the fix runs, through `bash scripts/python-service.sh --package devscene-flow-host test tests/test_setup_run.py`. The full suite runs later, in the Run gates phase.

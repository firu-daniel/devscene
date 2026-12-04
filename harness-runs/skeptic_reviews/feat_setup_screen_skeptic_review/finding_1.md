### 1. The setup row's reviewer dispatch crashes the driver on a run copy that has no `.dispatch_counter`, and the test suite plants one on a false premise

**File:** `devscene-flow-host/src/devscene_flow_host/host/setup_run.py` (`run_setup`): "counter = FileDispatchCounter(worktree, state_dir)"
**Class:** Wrong behaviour
**Failure:** If the run driver's setup row reaches `screen_review` in a run copy with no `<stateDir>/.dispatch_counter`, then GraphScene's `execute_set` calls `FileDispatchCounter.increment`, which raises `RecordError("the dispatch counter '<stateDir>/.dispatch_counter' does not exist")`, and `devscene-run-driver` exits `2`. The run is classified `failed` when it should have screened the file or parked.

**The defect.** `run_setup` builds `FileDispatchCounter(worktree, state_dir)`, and its docstring says the counter is "never reset". Nothing creates the file before this drive:

- `host/run_control.py` → `FileDispatchCounter.total` raises `RecordError` on `FileNotFoundError`. `increment` calls `total()` first. `tests/test_run_control.py` asserts the exact message: "the dispatch counter 'state/.dispatch_counter' does not exist".
- `graphscene/src/graphscene/engine/set_execution.py` calls `seq = counter.increment()` for every `Dispatch` member before launching it. Its `except BaseException:` block cancels the launched tasks and re-raises. `commands/run_driver.py` → `failure` turns that `RecordError` into exit `2`.
- The only code that creates the file is `host/planning_run.py` → `run_planning` → `counter.reset()`, and the planning row runs after every setup row (`host/engine_run.py` → the module docstring, steps 3 and 6).
- The setup session does not create it. `plugin/commands/branch-start-plan-autonomous.md` steps 1–4 and 4a do not mention the counter. `plugin/instructions/prompt_injection_screen.md` → `## Cost` says the opposite: "the screen runs before the engine's own dispatch counter is reset".
- The file is machine-local and git-ignored (`cli/src/generators/repoRoot.ts` lists `'.dispatch_counter'`; `harness-runs/.gitignore` line 50). `create-worktree.sh` makes each run copy with `git clone --shared` (`docs/watcher.md`, the `create-worktree.sh` row), so a new run copy has no counter until a planning drive has run in it.

**Why it is reachable.** The setup row runs on every launch, before planning. The first launch of a new run copy therefore has no counter. The same holds for every launch of a run copy where no planning drive has run yet, for example one whose earlier launches all parked in setup. On this branch the driver dispatches only for a file that changed after the setup session's screen (`docs/watcher.md` → **The sequence: three sessions in one launch subshell.**), so today the crash needs that window. The story index moves the screen out of the session in **Run mode and ledger creation** and the last setup item. Once that lands, every first launch dispatches here and fails.

**The justification is false (check 3).** `devscene-flow-host/tests/test_setup_run.py` plants the counter in `_plant`: `_write(root / "state" / ".dispatch_counter", "0\n")`. Its module docstring gives the reason as "the dispatch counter, which the setup session creates before the driver runs". The setup session does not create it, as shown above. Because every drive case in the file plants it, no case reaches the failure.

Confirmed by reading, not executed: the `RecordError` message is asserted by `tests/test_run_control.py`. The propagation through `execute_set` to exit `2` was read in the two source files named above, and no drive was run without the counter.

**Fix.**

1. In `devscene-flow-host/src/devscene_flow_host/host/setup_run.py`:
   - Add `DISPATCH_COUNTER_FILE` to the existing `from devscene_flow_host.host.run_control import (...)` list.
   - In `run_setup`, directly after `counter = FileDispatchCounter(worktree, state_dir)`, add:

     ```python
             if not (worktree / state_dir / DISPATCH_COUNTER_FILE).is_file():
                 counter.reset()
     ```

   - In the module docstring's `- The run:` bullet, replace "a `FileDispatchCounter` never reset (the screen's dispatches are bounded by the files to screen)" with "a `FileDispatchCounter` never reset, but created at `0` when its file is absent, since on a new run copy nothing creates it before `run_planning`'s reset (the screen's dispatches are bounded by the files to screen)".
2. In `devscene-flow-host/tests/test_setup_run.py`:
   - In the module docstring, replace "the task prompt and the dispatch counter, which the setup session creates before the driver runs, are planted under `tmp_path`" with "the task prompt and the dispatch counter are planted under `tmp_path`, the counter in every case but the one that drives a new run copy without it".
   - Add this case after `test_a_screened_file_dispatches_one_reviewer_records_safe_and_commits_p0`:

     ```python
     def test_a_screen_dispatch_with_no_dispatch_counter_creates_it_and_passes(
         tmp_path: Path,
     ) -> None:
         root = _plant(tmp_path, prompt=True, ledger=True, repo=True)
         (root / "state" / ".dispatch_counter").unlink()
         records = _records(tmp_path)
         _plant_cycling_screen(root, records, [(_PROMPT, _SHA_A)])
         log: list[str] = []

         outcome = _run(tmp_path, root, log, _claude(tmp_path, {"outcome": "SAFE"}))

         assert outcome.kind == "passed"
         assert (root / "state" / ".dispatch_counter").read_text(encoding="utf-8") == "1\n"
         assert _screened_lines(root) == [f"  - screened: {_PROMPT} sha256={_SHA_A}"]
     ```

This fix edits one test file, `devscene-flow-host/tests/test_setup_run.py`, and that is the test file it runs.

- **Deviations from plan:** Both replacement docstring texts are used word for word. To keep ruff's `E501` (100 columns) green under `bash scripts/typecheck.sh`, the paragraph after each replacement was re-wrapped: the rest of the `- The run:` bullet in `setup_run.py`, and the rest of the second paragraph of `test_setup_run.py`'s module docstring. Only line breaks changed.

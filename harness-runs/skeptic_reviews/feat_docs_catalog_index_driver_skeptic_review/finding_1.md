### 1. Open uncommitted docs ticks again before a launch answers STOP or the kill switch

**File:** `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` (`_drive`) — "if kill_switch_present(request.main_repo):" and "if FileRunSignals(worktree, state_dir).stop_requested():", both ahead of "for line in reopen_uncommitted_ticks(worktree, state_dir, branch):"

**Class:** Wrong behaviour
**Failure:** If the run driver launches with `<state_dir>/STOP` present over a checklist whose `INDEX` tick no commit holds, and no end-of-run check is configured, then it answers `stopped: stop` with every box still ticked on disk, and the watcher records the run as `completed` although the branch has no `INDEX` commit.

**Problem.** `CatalogCommits.save` ticks a box on disk before its commit, so a tick can be left on disk with no commit. `reopen_uncommitted_ticks` repairs that at the next launch, but `_drive` returns for the kill switch and for STOP before it gets there. `cli/templates/scripts/autonomous-watcher.sh` → `classify_run_exit` then reads the checklist on disk: it is `finished`, the stop kind is `stop` or `kill-switch`, and only two things make that `unfinished`: the kind `unfinished`, or a configured check. With no check configured the run falls through to `status completed` and "branch ready for review".

This is new on this branch. Before it, the driver never ticked the `INDEX`, so an uncommitted tick of the driver's always left at least one open box and the checklist could not read as finished.

**Why it is reachable.** The branch itself names the state: `driver_tick_unproven` pauses a run whose driver answered `stopped: unfinished` over a finished checklist, because "the tick may be in no commit, and only a next launch opens that box again". That happens when `save` is refused the commit and then cannot open the box again (its "was not opened again" line). The stall watchdog also resumes in the same copy after "reset failed … resuming anyway". The resume pass checks only the global `AUTONOMOUS_STOP`, not the run copy's `STOP`, so the driver is launched and meets the `STOP`. For the kill switch the window is narrower: the watcher defers a resume while it is present, so it must appear between that check and the driver's start.

It needs both an uncommitted final tick and a STOP, so it is rare. A job is not affected: its fresh checkout holds only committed ticks.

**Proof.** A probe over `tests/docs_catalog_drive_run.py` → `DocsCatalogRun` killed the driver between the `INDEX`'s tick and its commit, planted the signal, and drove once more:

```
bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_stop_over_uncommitted_tick.py
STOP (3, 'stopped: stop\n', '') commits: ()
  open boxes on disk: 0 | open boxes at HEAD: 1
  uncommitted: [' M state/docs_catalog/feat_x_docs.md', '?? docs/INDEX.md', '?? state/docs_catalog/reviews/index/review_0.md']
AUTONOMOUS_STOP (3, 'stopped: kill-switch\n', '') commits: ()
  open boxes on disk: 0 | open boxes at HEAD: 1
```

**Confirmed by reading, not run:** the watcher's half. `classify_run_exit` was read, and `cli/test/watcher-planning-driver.test.mjs` → "a finished docs checklist with no check configured, its driver stopped: stop: completed from the checklist" asserts that outcome for this answer. The ways the tick stays on disk were read as well; the probe made one with a kill.

**Fix.** Repair the ticks in the driver once a signal is found, directly before the signal's answer. A repair that cannot be made is narrated and never replaces that answer: on a detached `HEAD`, or over a checklist that is not UTF-8, both signals still exit `3` as they do today, and the checklist stays as it is. The watcher and its test stay as they are.

1. In `engine_run.py`, add beside `REOPENED_NARRATION`:

   ```python
   NOT_REOPENED_NARRATION: Final = "checklist: uncommitted ticks not opened again: {reason}"
   ```

   and, directly before `_act_before_rows`:

   ```python
   def _reopen_docs_ticks_at_a_signal(request: EngineRequest, state_dir: str) -> None:
       worktree, branch = request.worktree, request.branch
       drive = request.narrator(DRIVE_NARRATION)
       try:
           if read_current_branch(worktree) != branch or unfinished_docs_end_of_run(
               worktree, state_dir, branch
           ):
               return
           opened = reopen_uncommitted_ticks(worktree, state_dir, branch)
       except (RecordError, OSError, ValueError) as error:
           drive(NOT_REOPENED_NARRATION.format(reason=" ".join(str(error).split())))
           return
       for line in opened:
           drive(REOPENED_NARRATION.format(line=line))
   ```

2. In `_act_before_rows`, which only the two signals call, add directly after `on_docs = request.engine == DOCS_ENGINE`:

   ```python
       if on_docs:
           _reopen_docs_ticks_at_a_signal(request, state_dir)
   ```

   Leave `_drive` as it is, its `elif request.engine == DOCS_ENGINE and not unfinished_docs_end_of_run(…)` branch included: it serves a launch with no signal, and its errors keep propagating.

3. In the module docstring, add to the end of step 1 of the numbered list: on the `docs` engine, `host/catalog_ticks.py` → `reopen_uncommitted_ticks` is tried first, so that the watcher does not read an uncommitted tick as finished; it is skipped on another branch and while `unfinished_docs_end_of_run` holds; and a `RecordError`, `OSError` or `ValueError` there is narrated as `NOT_REOPENED_NARRATION` with `DRIVE_NARRATION` and never changes the answer. Leave the paragraph opening "On the `docs` engine the drive is steps 1 and 2, then, in this order:" as it is.

4. In `devscene-flow-host/tests/test_docs_catalog_index_interruptions.py`:
   - Add this case at the end of the section "a kill at the commit":

     ```python
     @pytest.mark.parametrize("detached", [False, True], ids=["on-the-branch", "detached-head"])
     @pytest.mark.parametrize(
         ("name", "answer"), [("STOP", "stop"), ("AUTONOMOUS_STOP", "kill-switch")]
     )
     def test_a_signal_at_a_launch_opens_a_killed_drives_tick_and_keeps_its_answer(
         tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str, answer: str, detached: bool
     ) -> None:
         run = _run(tmp_path, monkeypatch)
         _killed_at_the_commit(run, landed=False)
         if detached:
             git(run.copy, "checkout", "-q", "--detach")
         signal = (run.copy if name == "STOP" else run.main_repo) / "state" / name
         signal.parent.mkdir(exist_ok=True)
         signal.touch()

         assert run.drive() == Drive((3, f"stopped: {answer}\n", ""), (), ())

         assert run.read(CHECKLIST) == _checklist("x" if detached else " ")
         signal.unlink()
         if detached:
             git(run.copy, "checkout", "-q", "feat_x")
         _finish(run, [])
     ```

   - In the module docstring's list of cases, add: a launch that finds STOP or the kill switch opens a killed drive's tick again before it answers, and on a detached `HEAD` gives the same answer with the checklist as it was.
   - Under "Deliberately not covered", replace "The kill switch, which is read alike for every entry:" with "The kill switch over a checklist with no uncommitted tick, which is read alike for every entry:", re-wrapped to the line limit, and keep the file it points to.

**The fix as a probe.** Steps 1 and 2 were applied in memory. `harness-runs/scratch/skeptic_stop_fix_revised.py` drove both signals before and after them. Summarized, after them:

```
bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_stop_fix_revised.py
STOP | uncommitted tick: (3, 'stopped: stop\n', '')   open on disk: 1; the next launch makes the one commit with no docs agent
STOP | detached HEAD: (3, 'stopped: stop\n', '')   log: … not opened again: <copy>: HEAD is detached; no current branch
STOP | checklist not UTF-8: (3, 'stopped: stop\n', '')   log: … not opened again: <checklist>: not UTF-8 text
STOP | other branch: (3, 'stopped: stop\n', '')   the checklist is untouched
```

`AUTONOMOUS_STOP` gives the same four results with `stopped: kill-switch`. `harness-runs/scratch/skeptic_stop_fix_case.py` ran the body of step 4's case: with the fix all four variants pass; without it the two `on-the-branch` variants fail and the two `detached-head` variants pass, since they hold today's answer.

**Confirmed by reading, not run:** the two signal cases of `devscene-flow-host/tests/test_engine_run.py`, "test_a_docs_runs_stop_names_the_docs_command_and_leaves_the_checklist" and "test_a_docs_runs_kill_switch_stops_it_before_the_setup_row", leave no uncommitted tick, so the logs they compare gain no line.

**Deviations from plan:** The new case's second `parametrize` decorator is on one line, not three: `ruff format` requires it.

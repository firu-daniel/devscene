# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **The session table loses rows, because dispatch numbers repeat within one typed drive** — `task_2_plan.md`
   Task 2 keys an agent's row by `Launch.seq`, and Task 1 makes one typed `run` with all its `returned` calls one drive with one session table. `Launch.seq` comes from `FileDispatchCounter.increment`, and that counter goes back to 0 whenever the planning row or any loop row starts without resuming (`devscene-flow-host/src/devscene_flow_host/host/planning_run.py` and `host/loop_run.py`, `if not resuming: file_counter.reset()`). One typed drive crosses the setup, planning, implementation and four review rows, so numbers 1, 2, … come back several times. `Observations.session_ended` replaces the first row that carries the number (`self._table[seqs.index(seq)] = (seq, row)`), and `_running` is a dictionary keyed by the same number. `NodeSessions` avoids this for a headless drive by numbering from the stream files; its docstring says "`Launch.seq` is not used: the dispatch counter resets per drive".
   **Raised against:** "as `<seq> <node> <agent> <attempt>/<max> <outcome> - -`, `<seq>` being `Launch.seq`"
   **Must hold:** Within one typed drive every agent session has its own row, ended by its own return, however often the dispatch counter was reset between the rows of the engine's table, and a session still out is never dropped from the running ones by another with the same dispatch number.
   **Class:** Wrong build
   **Failure:** If the implementer keys the table by `Launch.seq` as Task 2 says, then the first implementer's return (number 1 again after the reset) overwrites the ended row of an earlier agent numbered 1 and leaves its own row at `running`, so the committed observations lack sessions a headless run records and show finished ones as running.
   **Fix:** In `task_2_plan.md`, have `note_started` and `TerminalSessions.record` identify a session by a key that is unique in the drive, such as a session number `Observations` counts on across calls, and show the dispatch number only as text if it is wanted. State how a return in a later call finds the key its hand-out got. Add a case to its Verification in which one drive hands out agents before and after a counter reset, and each gets one ended row. Restate the changed contract in `task_1_plan.md` (what the `drive` key stores), `task_8_plan.md` (the number agents are noted under) and `task_12_plan.md` (the stated difference in the number shown).

2. **The run's own uncommitted reports record is still asked about as the user's change** — `task_7_plan.md`
   Task 7 leaves out only what Task 4's `runs_closing_changes` names, which is the statistics, the observations, the digest and the summary. The run also writes `<state_dir>/run_summaries/<branch>_reports.json`. When its commit is refused and `HEAD` does not hold the file yet, `host/run_reports.py` → `commit_run_reports` leaves it on disk ("an untracked record stays"), and Task 8 runs `commit_run_reports` directly before `end_drive`. `host/end_of_run_step.py` → `_users_changes` counts an untracked file as the user's.
   **Raised against:** "In a typed run an end-of-run fix is not held up by a file the run itself left uncommitted."
   **Must hold:** Every file the run itself can leave uncommitted before the end-of-run checks, the run reports record included, is left out of the question before the first fix, while a user's own edit of such a file is still asked about.
   **Class:** Wrong behaviour
   **Failure:** If a typed run whose run reports commit was refused reaches an end-of-run check that needs its fix, then the step parks and asks the user to commit or move `<branch>_reports.json`, a file the user never touched, where a headless run applies the fix and goes on.
   **Fix:** In `task_7_plan.md`, widen the paths left out to include the run reports record when its bytes are the run's own, and add a case with a refused reports commit and a due fix. State in `task_4_plan.md` how the run's own bytes of that file are recognised (for example by the digest record, noted when the flow host writes the record), and in `task_8_plan.md` that the path is passed in. Add the case to `task_14_plan.md`'s leftover cases.

## Should Fix
1. **Scope register: sites no derivation entry reaches** — story index (`feat_terminal_task_closing_steps_on_graphs_story_plan.md`). Entries A, B and C were re-run and every file they print is a row; entry D reaches none. These sites are reached by no entry and have no row:
   - `plugin/instructions/terminal_walk.md`, which Task 19 changes.
   - `cli/templates/state-dir/scratch/README.md` and its self-adopted copy `harness-runs/scratch/README.md`. They say of the files there that "Nothing reads it" and list the named exceptions. Tasks 3 and 20 add `scratch/session_observations/<branch>.md`, which outlives a session and is read by the flow host. No task updates them; Tasks 18 and 23 are the natural owners.
   - `cli/templates/state-dir/autonomous_logs/README.md` and its self-adopted copy `harness-runs/autonomous_logs/README.md`. They say "Everything here is written by the run daemon", while Task 8 has a typed run write its observations record there.

   Corrected entry, strictly wider than B: add `action: done|^# (scratch|autonomous_logs)/` as further alternatives to entry B's pattern, over the same pathspecs. Run on its own over `plugin`, `docs`, `cli/templates` and `harness-runs/*/README.md`, that alternative prints the five sites above and otherwise only files that are already rows.

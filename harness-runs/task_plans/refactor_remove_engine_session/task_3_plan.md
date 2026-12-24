### Task 3 — Describe the watcher without an engine session in its header and comments

**Goal:** every comment of the watcher describes what it does after Task 2: it launches the run driver, and the driver starts every agent session.

**Depends on:** Task 2, after which:

- the launch subshell runs only the driver, and the driver's only accepted hand-off is `next: done`; any other answer with status `0` is a failed drive;
- `spawn_engine` takes `<branch> <worktree> <log_path> [fresh]`, and there is no launch prompt, `session_exec`, `engine_pipeline` or `ENGINE_COMMAND_*`;
- a round no longer needs the user-review command file to be ready.

**This task changes comments only.** No line of code changes.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`

**Work:**

- [ ] Opening of the header: the watcher starts the run driver for one of three engines, `task`, `user_review` and `docs`. Rewrite the table that maps an inbox file to a slash command so that it maps to the engine, with no slash spelling of a command in the file, and the paragraph **WHAT THIS COPY IMPLEMENTS**, whose resumes no longer go through the 4th and 5th arguments.
- [ ] **EVERY HEADLESS RUN TAKES THE RUN DRIVER** and the block above `spawn_engine`: drop the second half of the sequence, the round's literal and the ledger-entry hand-off, state the failed drive, and drop the command file from what a round needs. The block's flag string becomes the vector the driver receives after `--`, with `session_flags` as its one producer, and says that the driver adds `-p`, the output flags and the per-agent flags. Keep the reasons for the profile check, the environment sets, the job's extra directories and the ban on a permission bypass.
- [ ] The blocks that explain a mechanism through the watcher's own session: **BACKGROUND SUB-AGENTS ARE WAITED FOR**, **KEEP AWAKE**, **THE AGENT BINARY**, **THE SESSION'S ENVIRONMENT**, **PUSH REFUSALS**, **JOB MODE** (the pause note's clause, the bounded auto-resume) and the launch subshell's `PIPESTATUS` comment. Say which process each now concerns: the driver, or a session the driver starts. Dated measurements keep their text.
- [ ] The registry's field list and the function comments: `engine`, `launch_answered_set`, `resume_kind`, `driver_stop_kind`, `engine_pid`, and `pause_note_stale`, which no prompt reads any more and which now tells the next job whether a carried pause note is this run's; `planning_driver_run`, `launch_run`, `record_run_analytics`, `classify_run_exit`, the two resume passes and `begin_pause_resume`. Where a comment cites the planning fork's `Override 2(a)` as the reader of an answer, name the driver instead.
- [ ] The `run driver` REPRO entry: its stub is called only for node sessions, and the driver ends the run. Describe an outcome that a person who runs the entry really gets.

**Verification:**

- `git diff -U0 HEAD -- cli/templates/scripts/autonomous-watcher.sh` changes only comment lines.
- `grep -nE 'engine session|ENGINE_COMMAND|launch_prompt|handoff_prompt|session_exec|engine_pipeline|THE RUN DRIVER STARTED|launch prompt|/branch-start' cli/templates/scripts/autonomous-watcher.sh` has no hits.
- Every function, argument position and registry field a changed comment names exists in the file.

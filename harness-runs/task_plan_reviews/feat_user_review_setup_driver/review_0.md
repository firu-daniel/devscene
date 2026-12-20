# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_3_plan.md` — a plan updated before a parked question is reported as "nothing to add"** — target file: `task_3_plan.md`.
   The UI-test plan writer may write files and then return `questions` (`plugin/agents/ui-tests-plan-writer.md` → `### Return fields`, `ui_test_index`: *"`questions` after an augment wrote files"*), and `## Override L` commits those files on `questions` too. The round then parks with `RU` `[ ]`. The resumed session runs QA.0 again itself, so Task 3's `git log` rule, which covers only "a session that did not run QA.0", does not apply to it. Where the answer needs no further edit, `git status --short` prints nothing in that session and the bullet takes the "nothing to add" arm, although this round updated and committed the plan. The task prompt requires the Done summary of a headless round to say what happened to the UI-test plan.
   **Raised against:** "tells updated from nothing to add: any line means updated"
   **Must hold:** In the autonomous flow, the plan bullet says "updated" whenever this round committed a UI-test plan change, whichever session committed it and whether or not the last QA.0 run changed a file.
   **Class:** Wrong behaviour
   **Failure:** If the resumed orchestrator runs `git status --short -- <ui_test_index> <ui_test_files_dir>` after a QA.0 re-run that changes no file, then the Done summary says there was nothing to add while the branch carries this round's `chore: Add UI-test plan for <branch>` commit.
   **Fix:** In `task_3_plan.md`, make the Override L bullet's `git log` rule (a `chore: Add UI-test plan for <branch>` line above the round's `chore: Add flow-progress ledger for <branch>` line means updated) the fork's rule for every session, the one that ran QA.0 included. Keep the `git status` rule in the core for the flow that keeps no ledger. Take `tests_count` from the writer's return where this session has one, and say it is not available otherwise. Add this case to the walked rounds in **Verification**.

2. **`task_9_plan.md` — a setup park answered while the driver was unavailable can never be left** — target file: `task_9_plan.md`.
   `host/setup_run.py` → `run_setup` answers `park` for a saved `Interrupt` at a function node whenever no answered pair names that node. Task 9 keeps this for `restart` unset, which is every launch within a round. The plan also allows a launch without the driver in the same round (Task 4: "or when the driver could not run"). Sequence: the driver parks at `check_tree`; the person answers; that launch finds the flow host unprovisioned or the setting off, so an engine session runs and the watcher archives the pair (`autonomous-watcher.sh` → `classify_run_exit`, the union of `resumed_for_index` and `launch_answered_set`). A later launch of the round takes the driver again. The saved walk still holds the interrupt, no top-level pair exists, and the row answers `stopped: park` with no open question. The watcher finds no question file and an unfinished ledger and records `paused` / `unfinished`; every resume repeats it. `harness-runs/lessons.md` → `## Unattended control loops`: *"A park the run cannot honour on resume is not a park"*.
   **Raised against:** "With it unset, behaviour is as today."
   **Must hold:** For the `user_review` engine, the setup row answers "still parked" only while a top-level question is open. With none open and no pair naming the saved node, the start runs its checks again.
   **Class:** Wrong behaviour
   **Failure:** If the run driver drives a round whose answered `check_tree` park was archived by a launch without the driver, then it answers `stopped: park` with no question open, and every later resume does the same without reaching the engine session.
   **Fix:** In `task_9_plan.md`, extend the `SetupRequest` bullet: for the `user_review` engine with `restart` unset, a saved function-node `Interrupt` with no open top-level question and no answered pair naming its node starts again at the graph's start, which is safe because every node checks before it acts. An open question still parks, and an answered pair still continues at its node. Leave the `task` engine as it is. Add a `test_setup_run.py` case for a saved `check_tree` interrupt with its pair under `answered/`.

## Should Fix
1. **Scope register (story index) — sites the entries reach that no row covers.** Entries B and C reach parts of files whose rows name other parts only:
   - `docs/config.md` → the paragraph opening "Remote execution splits along the same line", on `execution.scriptDrivenPlanning`;
   - `docs/watcher.md` → step 7, "The session's exit is classified"; the `paused` row of the state table; "Node sessions, and the run's time."; the usage policy-knobs paragraph; the paragraph naming `/devscene:branch-qa-test` after "With `phases.qa` on";
   - `docs/remote-execution.md` → the lifecycle-event paragraph on `forge`; the planning-node-session row of the unmeasured table; "The step." on `Refuse a branch that changed the job's own files`.

   Add each as a row or widen rows 12, 13, 18 and 19. Two of them need `change` under Task 16: `docs/watcher.md` step 7 and the `paused` row say a clean driver stop over a finished ledger leaves end-of-run checks owed, which Task 12 limits to the `task` engine.

2. **`task_3_plan.md` — name the fork's two stale `QA.0` references in Work.** Moving the `<round>` resolution out of QA.0 makes two lines of `user_review_fixes_instructions_autonomous.md` wrong: Override I's "from the `<round>` QA.0 resolved onward", and Override L's "the core's `### QA.0` step 2". The Work bullet asks only for the core's mentions; the `git grep` in **Verification** is the only thing that would catch these.

## Nice to Have
1. **`task_9_plan.md` — the modified-files question.** After an API-overload self-pause the tree may hold one unfinished unit's edits (`plugin/instructions/autonomous_pause_and_ledger.md` §2.5), so a driven round will ask this question on that resume. One sentence saying that discarding such edits is safe, because the unit is still `[ ]` and is done again, would help the person answer.

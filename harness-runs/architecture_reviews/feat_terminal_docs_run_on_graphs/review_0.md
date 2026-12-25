# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — the terminal record is written without `RefusalStore`'s lock** — violates `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`.
   That document says a record the host keeps beside the walk is its own per-branch JSON file in a named subdirectory of `<stateDir>/.flow_walker_state/`, "written whole and only while `RefusalStore`'s lock is held". `terminal_runs/<branch>.json` is such a record. The task gives it a lock of its own and says that lock is never `RefusalStore`'s, so no write or clear of the record holds the mandated lock. The reason given, that the docs progress store takes `RefusalStore`'s lock inside a call, only rules out holding that lock for the whole call. It does not rule out taking it around one write, as `host/docs_progress.py` → `DocsProgressStore.write` and `clear` do.
   **Raised against:** "It is a lock of its own and never `RefusalStore`'s, which the docs progress store takes inside a call."
   **Must hold:** every write and every removal of the terminal record's file happens while `RefusalStore`'s lock for that branch is held, and the lock that keeps two calls apart is an addition to that, not a replacement.
   **Class:** Broken contract
   **Failure:** If the implementer builds `TerminalRecordStore.write` and `clear` as Task 2 states, then `terminal_runs/<branch>.json` is replaced and removed under `.flow_walker_state/` with `RefusalStore`'s lock not held, which the layer's conventions document forbids for every such record.
   **Fix:** In the `TerminalRecordStore` bullets, have `write` and `clear` each take `RefusalStore(repo_root, state_dir, branch).lock()` themselves around the one file operation, as `DocsProgressStore` does. Keep `lock()` as the separate, non-waiting per-call lock. State the order in the docstring: the call lock first, then `RefusalStore`'s, never held around a row or another store's write. Add a case to `test_terminal_record.py` that `write` waits for or is refused by a held `RefusalStore` lock.

2. **`task_4_plan.md` — the setup row passes the checklist's digest to the documents row in memory** — violates `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`.
   The document says nothing passes between phases in memory "except the facts `run_engine` alone sets on `EngineRequest`". `host/engine_run.py` states the same rule in its docstring. Task 4 has the setup row itself put the SHA-256 on the shared `TerminalDrive`, and Task 5's guard in the documents row reads it from there. That is a second channel between two rows, set by a row and invisible on `EngineRequest`.
   **Raised against:** "When the setup row passes, it hands `terminal` the SHA-256 the screen passed for the checklist, for Task 5's check."
   **Must hold:** the digest of the screened checklist reaches the documents row as a fact `run_engine` alone sets, or is read from a record on disk; no row leaves it on a shared object for the next row.
   **Class:** Broken contract
   **Failure:** If `run_engine` runs the setup row and then the documents row in one call as Task 4 states, then the documents row decides whether the checklist may be committed from a value the setup row left on the `TerminalDrive` in memory, a hand-over between phases the conventions document allows only to `run_engine` through `EngineRequest`.
   **Fix:** In Task 4, have `run_setup` return the screened checklist's SHA-256 on its outcome, and give `RowRequest` a field for it. In Task 7 (`task_7_plan.md`), have `run_engine` alone set it on `EngineRequest` after the setup row passes and hand it on through `_single_row_request`; on a resumed documents row it comes from `TerminalRecord.checklist`. Name the new fact in `EngineRequest`'s docstring, and correct Task 5's **Depends on:** line to match.

3. **`task_4_plan.md` — a verification bullet asks for test files the unit does not touch** — violates `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The test-run rule`, point 4.
   The three modules' suites are `test_setup_run.py`, `test_single_row.py` and `test_catalog_run.py`. None is in `### Targets`, whose only test file is the new `test_terminal_rows.py`. A verification bullet may name only a test file the unit creates or edits; the Run gates phase runs the rest.
   **Raised against:** "The existing suites of the three modules pass with no expected value changed."
   **Must hold:** no verification bullet of the task calls for the result of a test file the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer carries out this verification bullet, then it runs `tests/test_setup_run.py`, `tests/test_single_row.py` and `tests/test_catalog_run.py`, none of which the unit creates or edits, which is a forbidden test run.
   **Fix:** Remove the bullet. Where the property matters, state it as one the diff shows, for example that `git diff` touches no existing test file and every new branch in the three modules is behind `terminal is not None`, or put a case for a request without a `terminal` in the new `test_terminal_rows.py`.

4. **`task_5_plan.md` — `GuardedCatalogFunctions` raises an anticipated condition out of a function node** — violates `.claude/context/devscene-flow-host.md` → `## Errors` (a function in a flow's function table keeps GraphScene's node contract) and `.claude/context/graphscene.md` → `## Execution and run mode` ("an exception a defect").
   An edited checklist is an expected event with a planned answer, not a defect. The task has the `FunctionHost` raise `ChecklistEdited` before `next_catalog_entry` and `commit_catalog_entry`. The package already met this case for a held push: `host/push_points.py` states that no function node raises `HeldPushError`, because an exception out of `FunctionHost.run` is a defect. A function notes the condition on `HeldPushLatch` and returns, and the row's runner raises once the walk has stopped.
   **Raised against:** "a checklist whose SHA-256 is not the one the run may commit raises `ChecklistEdited`; Task 7 answers it with a new screen."
   **Must hold:** no function a `FunctionHost` runs raises for an edited checklist; the function returns a `NodeResult`, and the row's runner turns the condition into `ChecklistEdited` outside the walk.
   **Class:** Broken contract
   **Failure:** If the user edits the checklist and the documents row reaches `next_catalog_entry` as Task 5 builds it, then an exception leaves `FunctionHost.run` for an expected event, which the node contract defines as a defect and never as an answer.
   **Fix:** Follow the held-push shape. The guard notes the edit on a latch the row creates and returns `Failed("agent", …)` without running the inner function. `run_catalog_row` checks the latch when the walk stops at the resulting interrupt and raises `ChecklistEdited` before any question is written. Say so in the bullet, and have `test_users_changes.py` assert that the function returned, that the row raised, and that no question file was written. Task 7's handling of `ChecklistEdited` out of the row stays as it is.

5. **`task_7_plan.md` — a verification bullet asks for test files the unit does not touch** — violates `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The test-run rule`, point 4.
   The run driver's cases are in `test_run_driver_command.py`, `test_run_driver_control.py`, `test_run_driver_held_push.py` and `test_run_driver_walk.py`. `### Targets` lists none of them, only `test_drive_end.py` and `test_engine_run.py`.
   **Raised against:** "The run driver's own cases pass with no expected value changed."
   **Must hold:** no verification bullet of the task calls for the result of a test file the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer carries out this verification bullet, then it runs the `tests/test_run_driver_*.py` files, none of which the unit creates or edits, which is a forbidden test run.
   **Fix:** Remove the bullet. Cover the moved order and the joined `consumed` in the new `test_drive_end.py`, which the task already creates, and leave the run driver's own suites to the Run gates phase.

6. **`task_9_plan.md` — the rule that a hand-out is out of date is placed in `commands`** — violates `.claude/context/devscene-flow-host.md` → `## The internal layers`.
   That section gives `commands` parsing, rendering and exit statuses, and gives `host` "a harness rule over" a record. Whether a `returned` call still belongs to the saved run is such a rule: it compares the step token, the waiting nodes' return files, and the digests of the saved walk and the docs progress file. Task 9 puts it in `commands/terminal_run.py`, and no `host` task provides it, since Task 2 leaves the meaning of its values to others.
   **Raised against:** "refuse with exit `1`, changing nothing, when the record is missing, `--step` is not its token, a waiting node's return file is absent, or the walk's or the progress file's digest is no longer the recorded one"
   **Must hold:** a `host` module decides whether a `returned` call may go on and gives the reason when it may not; `commands/terminal_run.py` only turns that answer into the refusal line and exit `1`.
   **Class:** Broken contract
   **Failure:** If the implementer builds `returned` as Task 9 states, then `commands/terminal_run.py` hashes the saved walk and the progress record and rules on what they mean, a rule over the harness's records that the layer table places in `host`.
   **Fix:** Add to Task 2 a function in `host/terminal_record.py`, for example `refusal_of(record, *, step, repo_root, state_dir, branch) -> str | None`, that makes the four checks and returns the cause, with its cases in `test_terminal_record.py`. Task 3's `hold` takes its digests through the same module, so they are computed in one place. In Task 9, reduce the bullet to calling it and answering a cause with exit `1`.

7. **`task_16_plan.md` — `commit_calls.md` is planned without its `## Resolved values` table** — violates `.claude/context/plugin.md` → `## The sections an asset carries`.
   Every agent, command and instruction file carries a `## Resolved values` table ahead of the body, and an instruction document opens on its own H1 (`.claude/context/conventions.md` → `## The stack, in the words the rules below use`). The task names both for `terminal_walk.md` only. For `commit_calls.md` it lists just the moved section, whose body uses `<MAIN_REPO>`, `<repo_root>`, `<branch>` and `<scripts_dir>`. Those rows stay behind in the docs flow's file.
   **Raised against:** "`commit_calls.md`: `## Commit mechanics (single source of truth)` moved from `docs_orchestration_instructions_autonomous.md` with its heading, spelling rules, separate push call and exit list unchanged"
   **Must hold:** the plan calls for `commit_calls.md` to open on an H1 and to declare, in a `## Resolved values` table, each configuration- or runtime-derived token its body uses.
   **Class:** Broken contract
   **Failure:** If the implementer creates `commit_calls.md` from this bullet, then the file has no `## Resolved values` section and leaves `<scripts_dir>` and the other tokens of its commands undeclared, which the layer's conventions document forbids for an instruction file.
   **Fix:** Add to the bullet: an H1, then `## Resolved values` with only the tokens the moved body uses, `<MAIN_REPO>` and any path the citing flow gives being declared as taken from that flow. Keep the task's own bound that the file does not name `main_repo_resolution.md`.

## Should Fix
- **`task_2_plan.md` — the `scratch` directory name has its constant in the layer above.** `return_file` in `host` needs the name that `commands/run_reports.py` → `SCRATCH_DIRECTORY` defines, and `host` may not import `commands`. Move the `Final` down into a `records` module and import it from both, rather than spell it again (`.claude/context/devscene-flow-host.md` → `## Shared code and constants`).
- **`task_9_plan.md` — starting a drive gets a second copy.** `terminal_run.py` has to load the setup and table graphs, build the `RunReportsTarget` and make and remove the scratch directory "as the run driver builds them", and `commands/run_driver.py` holds all of that as private functions. Name one shared owner for both commands and add `run_driver.py` to the targets, as Task 7 does for the drive's end (`.claude/context/conventions.md` → `### Where a new responsibility goes`: a responsibility that already has a home does not get a second one).
- **`task_3_plan.md` — `AgentsNeeded` leaves `Executor.run` as an exception.** GraphScene's contract calls an exception out of `Executor.run` a defect that propagates unchanged after the other runs are cancelled (`.claude/context/graphscene.md` → `## Execution and run mode`). This is a suspension and not a failure, and GraphScene has no way to express one, so the design can stand. The module docstring should state that it relies on that propagation, and why every member of a set has registered before the cancellation.

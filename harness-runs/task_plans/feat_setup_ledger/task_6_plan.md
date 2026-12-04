### Task 6 — Add `--remote-skipped` to `devscene-run-driver`, re-point the driver's end-to-end suites and update the flow host's README

**Goal:** The setup session used to read the launch prompt's remote-job clause and record it on the ledger's `remote-skipped:` line. With that session gone, the run driver has to be told. This task:
- gives `devscene-run-driver` an optional `--remote-skipped <ids>` flag, carried into the drive;
- brings the driver's two end-to-end suites in line with the setup row's new commits and the gate's new place;
- brings `devscene-flow-host/README.md` in line with the driver's new place, its argv, the ledger node and the gate's placement.

**Depends on:**
- **Task 5**: `host/engine_run.py` → `EngineRequest.remote_skipped: tuple[str, ...] = ()`, threaded through `SetupRequest` into `SetupFunctions`. Task 5 also moves the gate. On a drive whose ledger exists, the gate runs before the setup row; otherwise it runs after.
- **Tasks 3, 2 and 4**: the setup row of the shipped graph walks `check_task_prompt → write_ledger → commit_ledger → screen … → commit_rescreened → mark_screened → commit_marked → setup_done`. On every drive past `check_task_prompt` it makes two commit-wrapper calls, both without `--push`:
  - `commit_ledger` → `--artifact ledger`. On a ledger already present, `write_ledger` answers `present` and the call still runs; the real wrapper's exit 3 makes it a no-op.
  - `commit_marked` → `--artifact ledger-flip --entry P0`, whether or not `mark_screened` wrote.
- **Task 1**: `host/ledger_creation.py` → `REMOTE_SKIPPABLE: Final = ("qa",)`, the ids that seed a `[-]`.

**Where this layer stops.**
- The watcher that passes `--remote-skipped qa` is **Task 7**'s. It passes the flag exactly when `autonomous-watcher.sh` → `job_qa_remote_skipped task` succeeds, and omits it otherwise.
- The developer documents under `docs/` are **Task 9**'s.
- The other suites that load `task_setup` were re-derived with `git grep -ln task_setup -- devscene-flow-host/tests`, and none of them asserts a wrapper-call list or the setup row's place in the drive:
  - `tests/test_run_driver_control.py`: its one `drive.wrapper ==` case is a `STOP` halt that precedes both the gate and the setup row.
  - `tests/test_call_failures.py`, `tests/test_planning_entry.py`, `tests/test_phases.py`, `tests/test_store.py`, `tests/test_graph_change.py`, `tests/test_screen_dispatch.py`, `tests/drive_scripts.py`: each names the flow or plants its own graph.
  - `tests/test_core_agreement.py` and `tests/core_agreement.py`: Tasks 3 and 4.
  - `tests/test_setup_run.py` and `tests/test_engine_run.py`: Task 5.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/test_run_driver_command.py`
- `devscene-flow-host/tests/test_run_driver_walk.py`
- `devscene-flow-host/README.md`

**Work:**

- [ ] `run_driver.py` — the flag:
  - Add `REMOTE_SKIPPED_FLAG: Final = "--remote-skipped"` and `REMOTE_SKIPPED_NONE: Final = "none"`. The flag is optional and takes one value. A repeat keeps the last, as every flag does.
  - The value `none` is `()`. Any other value is split on `,`, and every id must be in `REMOTE_SKIPPABLE`.
  - An empty value is `UsageError("--remote-skipped needs a value")` / `… a non-empty value`, worded as the required flags word it. An unknown id is a `UsageError` worded `unknown --remote-skipped id '<id>' (known: qa)`, with the known ids joined from `REMOTE_SKIPPABLE`.
  - `Invocation` gains `remote_skipped: tuple[str, ...]`, and `_drive` passes it to `EngineRequest(remote_skipped=…)`.
  - The module docstring's command line becomes `--engine <engine> --branch --worktree --main-repo --plugin-dir --flows --log --formatter [--plugin-dir-added] [--remote-skipped <ids>] -- <agent_cli> …`. Its narration sentence names the setup row's ledger node.
- [ ] `test_run_driver_command.py`:
  - **New `parse` cases**, each with a literal expectation:
    - absent → `()`;
    - `--remote-skipped qa` → `("qa",)`;
    - `--remote-skipped none` → `()`;
    - `--remote-skipped parity` → exit `2`, with exactly `run-driver: unknown --remote-skipped id 'parity' (known: qa)` on stderr;
    - `--remote-skipped` with no value → the usage fault's exact line.
  - **Drive cases the setup row and the gate move.** The planted `_LEDGER_TEMPLATE` has no `P0` line, so `mark_screened` inserts `- [x] P0. Untrusted input screened (prompt-injection-reviewer SAFE)` as the first `## Planning` line. The existing `"\n- skipped: none\n- graph-hash: {digest}\n\n## Planning\n"` substring assertion still holds.
    - `test_a_fully_resolved_ledger_hands_off_the_next_open_entry_consuming_nothing`: `drive_record(_records(root))` becomes `["commit-on-branch.sh --artifact ledger", "commit-on-branch.sh --artifact ledger-flip --entry P0"]`. The log list is unchanged.
    - `test_the_first_drive_records_and_commits_the_graph_hash`: the ledger exists, so the gate runs first.
      - `drive_record` becomes `["commit-on-branch.sh --artifact graph-hash", "commit-on-branch.sh --artifact ledger", "commit-on-branch.sh --artifact ledger-flip --entry P0"]`.
      - The log becomes `[f"[run-drive] graph: recorded {digest}", _SETUP_PASSED, "[run-drive] phase task_plan_writing: resolved", "[run-drive] hand-off: next A"]`.
    - `test_a_graph_stop_answer_is_a_fault_with_its_detail`: the gate stops before the setup row, so the log is exactly `"[run-drive] " + cause + "\n"`, with no `_SETUP_PASSED` line, and `drive_record` stays `[]`.
  - Update the header's rule: the `graph-hash` commit now comes before the setup row, the setup row makes the two commits above, and the new flag is included. Also update any case that asserts the full flag set.
- [ ] `test_run_driver_walk.py`: every ledger this suite plants exists and carries `- [x] P0.`. So in every drive the gate runs before the setup row, and the setup row adds `ledger` and then `ledger-flip --entry P0` to `drive.wrapper`, ahead of the planning row. The new literals:
  - `test_a_converging_first_drive_records_the_graph_hash_and_narrates_the_same_hand_off`:
    - `drive.wrapper == ["graph-hash", "ledger", "ledger-flip --entry P0", "plan-round --round 0 --flip P1", "task-plan --flip P3", "observations --push"]`.
    - Its comment reads that `graph-hash` is the gate's, before the setup row.
    - The `[run-drive] ` and `[plan-drive] ` lists are unchanged.
  - `test_a_full_walk_revises_once_and_hands_off`:
    - `drive.wrapper[:5] == ["ledger", "ledger-flip --entry P0", "plan-round --round 0", "plan-round --round 1 --flip P1", "task-plan --flip P3"]`.
    - `assert not [call … startswith("ledger-flip")]` becomes `[call for call in drive.wrapper if call.startswith("ledger-flip")] == ["ledger-flip --entry P0"]`.
  - `test_a_converging_drive_with_qa_makes_two_convergence_commits_each_followed_by_a_push` and `test_a_no_ui_drive_commits_the_p2_flip_alone_between_the_round_and_the_task_plan`: each `drive.scripts` list gains `"commit-on-branch.sh --artifact ledger"` and then `"commit-on-branch.sh --artifact ledger-flip --entry P0"` as its first two items, before the first `_push(drive)`. The setup row runs before the planning row's drive-start publish, and neither setup commit is followed by a push of its own.
  - **The header's rule.** It now states that:
    - the setup row commits `ledger` and `ledger-flip --entry P0`, neither carrying `--push`, before the planning row's first `push-branch.sh --hold-workflows`;
    - *"A first drive records and commits the graph hash before the walk"* becomes "before the setup row".
    - Its sentence *"A converging walk's function nodes make one commit per artifact"* still describes the planning row's commits.
- [ ] `devscene-flow-host/README.md`:
  - The `devscene-run-driver` paragraph: drop *"the watcher's middle step between its setup session and its engine session"*. The driver is now the watcher's first step on a script-driven launch, before its engine session. Its command line gains `[--remote-skipped <ids>]`.
  - **The graph-change gate.**: replace *"after the ledger check and before any row"* with the two placements Task 5 built.
  - The list of what the host commits, beside the existing `- graph-hash:` item:
    - add `write_ledger` / `commit_ledger` (the `ledger` artifact, committed without `--push` and pushed by the planning row's drive-start publish);
    - add `mark_screened` / `commit_marked` (`ledger-flip --entry P0`);
    - say that the gate still records the line on a ledger that has none, such as one an engine session wrote with the pilot off.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_command.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_walk.py` passes, run as its own plain command.
- Grep `devscene-flow-host/README.md` for `setup session` and find no line that still describes the watcher launching one. Grep it for `ledger --push` and find no line naming it as the driver's creation call.

**Deviations from plan:** The README's `## What it reads, answers and keeps` → **The run driver.** paragraph still gave the pre-Task-5 drive order (gate after the setup rows) and a setup cycle with no `write_ledger` / `commit_ledger` / `mark_screened` / `commit_marked`; the plan's README bullets did not name it, but leaving it would contradict the gate paragraph this task rewrote, so it was brought in line too (order clause, the ledger nodes ahead of the screen, the two marking nodes before `setup_done`). The `--remote-skipped` argument also got its own row in the command-line argument table and the required-flags sentence below it, beside the usage line the plan named.

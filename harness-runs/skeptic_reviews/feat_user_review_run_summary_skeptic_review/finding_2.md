### 2. A kill between the `R5` tick and its commit leaves the section uncommitted and parks the next round's launch

**File:** `devscene-flow-host/src/devscene_flow_host/host/fix_item_entry.py` (`_RESOLVED_MARKS`) — "REVIEW_DIGEST_ENTRY,"
**Class:** Wrong behaviour
**Failure:** If the run driver relaunches a round killed after the `R5` tick and before its commit, then it commits `R5` without the section and the next round's launch parks on the modified run summary.

**Problem.** This branch makes `R5` ride on the run summary's commit (`plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override M — the round's section of the run summary (autonomous fork only)` step 2). `commit-on-branch.sh` ticks the ledger on disk before it commits, and its header states that a `SIGKILL` between the two leaves the tick on disk uncommitted. The same state follows when the session is killed between the edit and the commit of Override M's flip-alone arm, with a new section still on disk after a failed put-back.

`reopen_uncommitted_tick` exists for this case and covers the other ride-on entry, `R5c`, but `R5` was not added. On the relaunch, with `execution.scriptDrivenPlanning` on:

1. `reopen_uncommitted_tick` leaves the `R5` tick.
2. `unfinished_summary_paths` reads `R5` open in `HEAD`, so the modified summary does not park.
3. The setup graph's `commit_ledger` commits the ledger as it is on disk, so `R5` lands without the section.
4. No entry is open, so the driver answers `next: done`, and the watcher runs no engine session (`cli/templates/scripts/autonomous-watcher.sh` → `planning_driver_run`). Nothing commits the section, and the `completed` notification does not name the file.
5. The next round's ledger has `R5c` open, so the summary is no longer left out, and `check_tree` parks on it.

This breaks two requirements of the task prompt: "nothing it leaves behind parks a later round's launch", and the section being committed when the round completes. It also contradicts the decision record in `docs/flow-graph-walker.md`, "a session killed before the commit leaves `R5` open in `HEAD`, so the next one finds it open and finishes the step".

**Proof.** A probe ran on the fixture of `devscene-run-report/tests/test_review_round_command.py` (`_planted`), with `bash scripts/python-service.sh --package devscene-run-report probe`. It ran `write-round`, ticked `R5` on disk only, then ran the launch's own steps:

```
reopened: False
exempt paths: ('harness-runs/run_summaries/feat_x.md',)
commit_ledger: committed
check_tree: unmodified
first open: None
status: ' M harness-runs/run_summaries/feat_x.md'
-- round 3 launch
exempt paths: ()
check_tree: modified, 'harness-runs/run_summaries/feat_x.md'
```

Step 4's `next: done` hand-off and the watcher's answer to it were read in the code, not run.

**Fix.** Reopen `R5` as `R5c` is reopened. The next session then starts at `R5`, finds the section already in the file, and commits both.

1. In `devscene-flow-host/src/devscene_flow_host/host/fix_item_entry.py`, import `ROUND_COMPLETE_ENTRY` from `devscene_flow_host.records.ledger` and add it to the tuple in `_RESOLVED_MARKS`, after `REVIEW_DIGEST_ENTRY`. The pattern requires a `.` after the id, so `R5` does not match `R5s`, `R5o`, `R5c` or `R5d`. In the docstring, change "each of `R3`, `RU`, `RG` and `R5c`" to "each of `R3`, `RU`, `RG`, `R5c` and `R5`".
2. In `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`, step 3 of the module docstring, change "`R3`'s and `R5c`'s ticks must each land in their own commit" to "`R3`'s, `R5c`'s and `R5`'s ticks must each land in their own commit".
3. In `devscene-flow-host/README.md`, change "reopens each `R3`, `RU`, `RG` or `R5c` tick" to "reopens each `R3`, `RU`, `RG`, `R5c` or `R5` tick".
4. In `devscene-flow-host/tests/test_fix_item_entry.py`, name `R5` beside `R5c` in the module docstring, and add one case: `HEAD`'s ledger has `- [x] R5c. …` and `- [ ] R5. …`, the disk has `- [x] R5. …`. The first call answers `True` and leaves the bytes `HEAD` holds; the second answers `False`.
5. In `devscene-flow-host/tests/test_user_review_digest_interruptions.py`, add one case beside `test_a_summary_an_engine_session_left_uncommitted_does_not_park_the_relaunch`: the same setup, with `R5` also ticked on disk only. The relaunch answers `_NEXT_R5`, `HEAD` still has `R5` open, and the summary keeps its uncommitted section. Name it in the module docstring's list.
6. In `docs/flow-graph-walker.md` → `### A user-review round's section of the run summary`, bullet **The section and `R5` land in one commit.**, add after its **Reason** sentence: "A tick that only the disk holds is reopened first (`host/fix_item_entry.py` → `reopen_uncommitted_tick`)."

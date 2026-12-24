# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_7_plan.md` / `task_5_plan.md` — renaming the fixes fork's reroute heading leaves the user-review command citing the old one**
   Task 7 renames the subsection of `plugin/instructions/user_review_fixes_instructions_autonomous.md`. `plugin/commands/branch-start-user-review-fix-autonomous.md` step 7 cites that subsection by its full old heading ("stated in full in that section's `` ### `<escalate>` / `<ask>` — the park-and-yield clarification reroute ``"). The command is not in Task 7's Targets, and Task 7 names no citer outside its own files. Task 5 owns the command, runs earlier, and does not say that this heading citation changes; it only asks for the bindings to be described "as surfacing live". Task 15's last verification greps for `the park-and-yield clarification reroute` and allows hits only in the conventions document, dated entries and research, but the command is outside Task 15's Targets and layer.
   **Raised against:** "The task fork keeps its heading; the fixes fork's becomes ``### `<escalate>` / `<ask>` — the clarification reroute``."
   **Must hold:** after the `plugin` tasks, every citation of the fixes fork's reroute subsection, the one in the user-review command included, resolves to the heading that exists, and one named task owns that edit.
   **Class:** Broken contract
   **Failure:** If the implementer does Task 7's heading rename as written, then step 7 of `plugin/commands/branch-start-user-review-fix-autonomous.md` cites a heading that no longer exists in the fixes fork, and Task 15's closing grep reports a file that Task 15 may not edit.
   **Fix:** In `task_5_plan.md`, first Work bullet, say that step 7 of the user-review command drops the heading citation, or cites the binding by its row in `## Mode contract — bindings`. Alternatively, in `task_7_plan.md`, add `plugin/commands/branch-start-user-review-fix-autonomous.md` to Targets for this one citation and name it in the first Work bullet. Either way, add a `**Verification:**` grep in `task_7_plan.md` that `the park-and-yield clarification reroute` has no hit under `plugin/`.

2. **`task_14_plan.md` — `docs/cli.md` keeps two references to the removed `<gate_launcher>` binding**
   Task 14's `docs/cli.md` bullet and register row 12 list three changes: the `run-summary.sh` callers, the refused push, and the measured launch prompt. The file also names the binding twice, and neither place is listed:
   - under **What a host needs.**: "an autonomous engine started by hand (its manual / interactive entry point) bind `<gate_launcher>` to `none` … (`plugin/instructions/plan_orchestration_instructions_semi_autonomous.md` and `plugin/instructions/plan_orchestration_instructions_autonomous.md`, each → `## Mode contract — bindings`)";
   - under **Four scripts run outside the sandbox, each in one spelling.**: "`### G.1 Run the gates`, step 2, through the `<gate_launcher>` binding the autonomous forks set".

   Task 7 removes that binding from the core, the mode contract and all four forks, and G.1 step 2 then issues the run form. Task 15's last verification greps for `gate_launcher` and allows hits only in the conventions document, dated entries and research, but `docs/cli.md` is not a Task 15 target.
   **Raised against:** "`docs/cli.md`: `run-summary.sh` is called by the run driver or by the session of a flow typed in a terminal; a push that is refused is one an agent or the driver makes; the measurement it points to in `docs/development.md` §6 is of a launch prompt the watcher no longer sends."
   **Must hold:** no sentence of `docs/cli.md` cites the removed binding or the removed entry-point split. The document says that the run driver alone issues the gate launcher and that a session of a flow typed in a terminal issues the run form.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 14's `docs/cli.md` bullet, then both `<gate_launcher>` citations stay and point at binding rows Task 7 deleted, and Task 15's closing `gate_launcher` grep fails on a file outside its Targets.
   **Fix:** In `task_14_plan.md`, add both passages to the `docs/cli.md` Work bullet, stating the facts from Task 7 that they need (the binding is gone; G.1 step 2 issues `run-test-suite.sh` directly; only the run driver's Run gates rows issue `launch-sandboxed-gates.sh`). Add Task 7 to `**Depends on:**` and `gate_launcher` to the first verification grep. In the story index, extend register row 12's `Site` cell with the two anchors.

## Should Fix
1. **Scope register — sites that say the watcher runs a slash command, which no derivation entry reaches or whose disposition is wrong.** All are descriptions and no step fails.
   - Entry A misses `README.md` ("The filename picks the engine command, …") and `cli/templates/state-dir/autonomous_inbox/README.md` ("it selects the engine command, …"). It also misses the self-adopted `harness-runs/autonomous_inbox/README.md`, which takes the same `no-change` reason as rows 7 and 8.
   - Row 63 (`plugin/commands/branch-user-review.md`) is `no-change`, but the file says that the watcher "launches `/devscene:branch-start-user-review-fix-autonomous`". It should be `change`, owned by Task 5.
   - Task 7 does not name the fixes fork's `<next_step_note>`, which tells the user that "the watcher relaunches `/devscene:branch-start-user-review-fix-autonomous`".
   - `.claude/context/plugin.md` ("a slash command a user or the watcher invokes") is a conventions document, so it would be a `no-change` row recorded in `corpus_staleness`.
   - A strictly wider entry A adds these alternatives to its pattern: `engine command`, `launches ./devscene:branch-start`, `user or the watcher invokes`. The files it newly reaches, such as `plugin/commands/branch-prompt.md`, need a row too.
2. **`task_4_plan.md` — two shipped comments that no task owns.** The header of `cli/templates/scripts/autonomous-format-stream.sh` says "WHO PIPES INTO IT. The watcher, and only the watcher: it starts the agent CLI", which is false once only the driver starts sessions. The `pause_note_stale` field comment in `cli/templates/scripts/lib/harness-run-lib.sh` says that the next pause resume "must not name PAUSE_PROGRESS.md", but after Task 2 no resume names a note. The prompt asks for comments that describe a run without an engine session.
3. **`task_14_plan.md` — the workflow park point in `docs/remote-execution.md`.** The bullet on workflow edits cites the task fork's **A workflow park point.** paragraph for where to commit "in a local run and in a job alike". Task 7 removes the question file and the GitHub job from that paragraph, so the citation should point at the flow host's park template or be dropped.
4. **`task_15_plan.md` — `bash scripts/check-command-spelling.sh` in the verification.** It is gate 6d, which the test-run rule leaves to the Run gates round, although this task edits the script. Running it here gives no wrong result, so this is not graded higher. Either say that it is named as the task's own edited file, or check the exemption table by reading it against the two changed files.

## Nice to Have
1. **`task_8_plan.md`** — `plugin/docs/AUTONOMOUS_FLOW.md` → `## Out of scope in this release` calls the watcher "a thin adapter over the engine commands", and `ARCHITECTURE.md` quotes that sentence. Naming it in Tasks 8 and 15 would keep the quote and its source in step.

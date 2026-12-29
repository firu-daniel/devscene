# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **A committed list that cannot be read ends the call as a fault instead of a question** — `task_7_plan.md`.
   The task prompt requires that "a list that cannot be read" is asked about in the terminal. Task 7 has `_reopen_loop_ticks` also reopen the ticks of the last failed round's list. To find that list it has to call `records/ui_test_rounds.py` → `read_test_round`, which reads `HEAD`'s copy through `read_committed_readiness` and raises `RecordError` when that copy has no `## Phase 2 Readiness — Ordered Fix List` section.
   `_reopen_loop_ticks` runs in `host/engine_run.py` → `_run_start`, before the gate and before any row, and nothing there catches a `RecordError`. `commands/flow_walker.py` → `failure` turns it into exit `2`. So the tests' row never reaches `resolve`, the node that asks about this file today. `host/interactive_tests_run.py` → `_reopen_ticks` suppresses the same error for this reason: "`resolve` meets the same unreadable file and asks about it."
   The new row's resolved check and its runner call `read_test_round` too. They meet the same error whenever the tests' row is passed over: an answered `pick` question after the user committed a list that is still unreadable, or a `returned` for an implementer that was out.
   Task 4 covers only a list that is unreadable on disk, inside `decide_loop_entry`. No case in Task 7's **Tests** bullet covers this one.
   **Raised against:** "`_reopen_loop_ticks`, with a `terminal` and `E` open, also reopens the ticks of the last failed round's list."
   **Must hold:** In a typed task run with `E` open, a last failed round's list that `read_test_round` cannot read, in `HEAD` or on disk, always ends in a question in the terminal, and no step of the engine before or around the two rows ends the call with that `RecordError`.
   **Class:** Wrong build
   **Failure:** If the implementer extends `_reopen_loop_ticks` as Task 7 states, then a typed `run` over a committed round list with no readiness section exits `2` with a `flow-walker:` line and asks nothing, where today it asks.
   **Fix:** In `task_7_plan.md`, extend the **What surrounds it.** bullet: the reopening of the round's list leaves a `RecordError` to the tests' row, as `interactive_tests_run.py` → `_reopen_ticks` does. In **The row.** or **The order.**, state that when `read_test_round` raises, the tests' row is not passed over, so that `resolve` asks, and state what a `returned` for an implementer does then. Add to the **Tests** bullet one case with a committed list that has no readiness section, which ends in a question at a typed `run`.

2. **The plan keeps a documented command that its own deletion makes fail** — `task_19_plan.md`.
   `docs/remote-execution.md` → **Push frequency — a finding, not a change.** tells the reader to "Re-derive the answer from the repository root" and gives `grep -n "Post-commit push" plugin/instructions/plan_orchestration_instructions_autonomous.md` in a fenced block. Task 18 deletes that file. Task 19 keeps the command "as part of a dated record", but the passage has no date and is written as a present instruction. The sentence after it, "The paragraph it reaches states …", also points at text that will be gone.
   Round 0 graded this a Should Fix because the command already matches nothing. `finding_grades.md` → `## Calibration` grades a documented command that fails when run as a Must Fix, and after Task 18 it fails outright.
   **Raised against:** "The recorded `grep` command further up stays, as part of a dated record."
   **Must hold:** No command `docs/remote-execution.md` tells its reader to run names a file this branch deletes.
   **Class:** Wrong action from operative text
   **Failure:** If a maintainer runs the `grep` of **Push frequency** from the repository root as the passage says, then it prints `No such file or directory` and exits `2`, and no paragraph is reached.
   **Fix:** In `task_19_plan.md`, replace the last sentence of the `remote-execution.md` bullet: the passage loses the command and the words "Re-derive the answer from the repository root" and "The paragraph it reaches states that", and states the rule with a citation that exists, such as `plugin/instructions/user_review_fixes_instructions_autonomous.md` for the commits a session makes and `devscene-flow-host/src/devscene_flow_host/host/push_points.py` for the flow host's pushes. Add a **Verification** bullet: `git grep -n "plan_orchestration_instructions_autonomous" -- docs/remote-execution.md` prints nothing.

## Should Fix
1. **A comment and a docstring that become false are not scheduled** — `task_5_plan.md`. In `records/unit_commits.py`, the comment above `_ROUND_TOKEN_WORDS` says that "only the session of a flow typed in a terminal commits the QA fixes", and the docstring says that only `round_unit_commits` keeps a `QA finding`. Both are wrong once the flow host commits these fixes and `qa_fix_commits` exists. Have the first Work bullet correct them.
2. **The new graph is not held to the canonical loop** — `task_6_plan.md`. `devscene-flow-host/tests/test_entry_loop_graph.py` compares each shipped loop graph with a variant of `entry_loop_graph.py` → `entry_loop_document`. The new graph is the variant with neither `review` nor `closes_row`, under its own `flow` and `description`, and no task adds that comparison. Task 1 checks it only by a one-time reading. Add the file to Task 6's targets, with that one case.
3. **The row count in `docs/watcher.md` is not scheduled** — `task_19_plan.md`. The paragraph **The sequence for a task run.** says that the task engine's table has "thirteen rows" and lists them. Task 7 makes it fourteen. The `watcher.md` bullet names two other passages; add this one.

## Nice to Have
1. **Gate 3's list of graphs** — `task_18_plan.md`. `docs/development.md` → **Gate 3** names each graph `validate:graphscene-schema` validates. It already lacks `task_interactive_tests` and will lack the new graph too. Register row 26 marks the file `no-change`. Adding both names there would make the list complete.

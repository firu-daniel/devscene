### Task 6 — Act on a stopped update: parks, pauses and stops

**Goal:** Turn each way the walk of `user_review_ui_test_plan` can stop into the right park, pause or stop, with every question and the writer's reason in the park.

**Depends on:**

- Task 1: `<writer_ask>` is reached from `ui_tests_writer` on `blocker` and `error`, and from `commit_questions` on `committed`; `<ask>` from a function node on `error` and `landed_wrong`; and the stop binding `<escalate>` from `commit_update` alone, with reason `plan_changed`, when its second `redo` in a walk reaches the cap of the counter `redo`.
- Task 2: `records/ui_test_plan_parks.py` → `UI_TEST_PLAN_PARK_LINE`, the line that ties a park to its round; and `read_open_update_parks(repo_root, state_dir, branch, flow, number)`, the open questions of that flow and round.
- Task 4: `UI_TESTS_WRITER_NODE`, `WRITER_ASK_BINDING` and the outcome names, in `host/ui_test_plan_dispatch.py`.
- Task 5: a `redo` of `commit_ui_test_update` is a `Completed` whose `detail` names its cause on one line. `NodeSessions.launch_result("commit_update")` returns it.

**Where this task stops.** Task 7 runs the walk, hands over its exit and the `NodeSessions`, and checks for a park that is still open before anything runs.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_exits.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_templates/questions.md`, `not_done.md`, `plan_changed.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/row_walk.py`
- `devscene-flow-host/tests/test_ui_test_plan_exits.py` (new), `tests/test_row_walk.py`

**Work:**

- [ ] `act_on_ui_test_plan_exit`: `End` is `handed_off`; `<writer_ask>` from `commit_questions` is the questions park and from the writer the not-done park; `<ask>` is the failed-call park, its title and text from `host/call_failures.py` → `function_failure_park`; a `Stop` with the reason `PLAN_CHANGED_REASON` (`plan_changed`, a `Final` of this module) is the plan-changed park; the three halts are `act_on_halt`'s, with phase `QA (UI-test plan)`; any other exit is a `ValueError`.
- [ ] Every park's body opens with the round line, then a blank line. The questions park and the not-done park are raised by `user_review_ui_test_plan ui_tests_writer`, never by the commit node, because only a writer's answer goes to the writer. A failed-call park is raised by `user_review_ui_test_plan <node>`, `<node>` being the function node that failed (`commit_questions`, `commit_update` or `tick`). The plan-changed park is raised by `user_review_ui_test_plan commit_update`. Do not pass on `function_failure_park`'s `raised_by`, which is the bare node id: Task 2's `read_update_pairs` and `read_open_update_parks` return only questions whose `Raised by: ` text opens with the flow name. Write all four parks with `host/run_records.py` → `write_park`, not `park_once`: `park_once` goes by the raiser alone, so an earlier round's unanswered question would swallow this round's.
- [ ] The questions park has one `## Q<k>` section per returned question, its first line the heading. The not-done park quotes the `blocker` field, or for a failed writer the last reason and the attempts. Both say that the next run reads the answer and starts from the committed plan, and that an uncommitted edit of the plan must be committed before answering. The plan-changed park quotes the `Stop`'s `summary` and the last `redo`'s `detail`, and says that nothing was committed and the writer is not started again until the question is answered. It then says what to do: stop whatever edits the plan's index or per-test folder, named by their repo-relative paths, commit any edit to keep, and answer; the next run starts the writer from the committed plan and does not hand it the answer. Reuse `host/run_exits.py`'s headings, observation texts and narration lines, and list the fields read in a `RETURN_FIELD_READS`.
- [ ] `row_walk.py` → `act_on_halt` takes a keyword `reentry_command`, default as `act_on_exit`'s, and passes it on. This row gives the user-review engine's row of `REENTRY_COMMANDS`, so a STOP names the round's command.
- [ ] The suites: the whole text of each park, the failed call's included, whose line at `commit_update` is `Raised by: user_review_ui_test_plan commit_update (script-driven planning)`; `read_open_update_parks` returns each of the four parks; the plan-changed park is one question file, with its cause and the same raiser line; a `Stop` with any other reason is a `ValueError`; two questions in one file; a blocker, and a writer that failed three times; an open question of round 1 at the same node does not stop round 2's; each halt's pause files and kind; the STOP line's command; every `RETURN_FIELD_READS` field is declared in `plugin/schemas/ui-tests-plan-writer.return.json`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ui_test_plan_exits.py` passes, and so does `tests/test_row_walk.py`, run the same way.
- No park names a location on this machine.

**Deviations from plan:**

- **Assumption:** `act_on_ui_test_plan_exit` takes a keyword `home`, which Task 7 passes, because every park's body goes through `machine_path_cleaner`: a blocker or a failure reason can quote an absolute path. Reversible: one parameter with no caller yet.
- **Assumption:** the not-done park is observed as `ESCALATE_PROBLEM` with `ASK_EVIDENCE`, since `ESCALATE_EVIDENCE` names the binding `<escalate>` and this park is taken at `<writer_ask>`. Reversible: one observation's wording.

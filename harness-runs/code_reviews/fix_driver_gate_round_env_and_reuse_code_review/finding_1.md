### 1. An answered `questions` park from G.2 collects the old `fail` again, and nothing tells the user how to get a fresh run

**File:** `plugin/instructions/plan_orchestration_instructions_core.md` (`### G.2 Write and review the test fix plan`) — "It does not name the index — the planner wrote none."; and `devscene-flow-host/src/devscene_flow_host/host/gates_parks.py` (`gates_park`) — "template, title = WRITER_TEMPLATE, WRITER_TITLE"
**Class:** Broken contract
**Failure:** If the user clears a flaky failure's cause outside the branch and answers the `questions` park that `test-fix-plan-writer` raised, then a drive resumed in the same checkout collects the same old `fail` without running a gate and the writer is dispatched on the same log again.

The broken contract is the ledger rule in `harness-runs/lessons.md`: "A park the run cannot honour on resume is not a park: an outcome the next drive would refuse again fails the run instead of offering a re-run."

A `questions` return without the `Park answer:` clause leaves no index pending, so the answer "is read by no agent" (`### G.0 Resolve the round` → **Which Phase G answers G.0 consumes.**) and the resume re-enters G.1 for the same round. Before this branch, the driver's observations commit moved HEAD, so G.1 ran the gates again and a cleared cause showed up as a `pass`. Now a commit to the state directory keeps the verdict, so G.1 collects the old `fail`. This branch tells the user about that in the round-cap escalation only (`### G.1 Run the gates`, the round-cap `fail <log>` bullet). `### G.5` states the G.2 case for the orchestrator, and no text reaches the person who answers the park.

This holds only where the run resumes in the same checkout. An answered run in a GitHub job resumes in a new job from a new checkout. Git ignores `test_run_logs/`, and the state bundle does not carry it (`cli/templates/scripts/lib/harness-run-lib.sh` → `hr_remote_bundle_write`), so that job finds no finished run and runs the gates again. The `.commit` file of the old job is gone with its runner. The question text must cover both cases, because `cli/templates/scripts/remote-run.sh` → `forge_question_body` posts it as a GitHub comment. `### G.5` already states this exception ("or where the checkout no longer holds that run's files"); G.1's round-cap bullet omits it, so the fix adds it there too.

The reuse itself is right and stays. The park has to say what an answer does and does not do. A `blocker` park needs no change: its cause is an unreadable path, and G.2 reads it again on resume. Parks under the clause need none either, because their answer is consumed.

Checked by a probe of the template `run-test-suite.sh` (`--no-detach`, in a throwaway repository): after a `fail`, a state-directory commit returned the same `fail` with no second gate run, and deleting `<label>.commit` started a fresh run and kept the old one under `replaced/`. The resume path through G.0, G.1 and G.2, and the GitHub job's resume, were read, not executed.

**Fix, in the `plugin` layer**, both in `plugin/instructions/plan_orchestration_instructions_core.md`:

1. In `### G.2`, the bullet opening "An `outcome` of `questions` or `blocker`, **without** the clause", append after "It does not name the index — the planner wrote none.":

   ```
   For `questions`, state also what an answer does to the gates. Where the run resumes in this checkout, an answer alone runs no gate: no agent reads it, and the resumed phase collects this round's `fail` again unless one of the two acts G.1's round-cap bullet names is done before the park is answered. Give the resolved path of that bullet's `.commit` file. A run resumed in a new GitHub job starts from a new checkout, so it runs the gates again and needs neither act.
   ```

2. In `### G.1 Run the gates`, the `fail <log>` bullet for `<gate_round>` ≥ `MAX_GATE_ROUNDS`, add a third sub-bullet directly after the one opening "With neither, the resumed phase collects this round's `fail` again":

   ```
     - Both points above hold only where the checkout still holds that run's files. A run resumed in a new GitHub job starts from a new checkout, so it runs the gates again and needs neither act.
   ```

   Keep the two existing sub-bullets and "Never delete that file yourself." as they are. `### G.5` already agrees and needs no edit.

**Fix, in the `devscene-flow-host` layer:**

1. Add `devscene-flow-host/src/devscene_flow_host/host/gates_templates/rerun_note.md`:

   ```
   No agent reads an answer to this park. What the gates do next depends on where the run resumes.

   In the same checkout, as a local run does, an answer alone runs no gate: the resumed phase collects round <gate_round>'s `fail` again. To get a fresh gate run, do one of these before answering:

   - Commit a change outside the state directory on this branch.
   - Where the cause was cleared outside the branch, delete `<commit_path>`.

   In a new GitHub job, the run starts from a new checkout and runs the gates again. Neither step is needed, and the file named above is not there to delete.
   ```

2. In `host/gates_parks.py`, add `RERUN_NOTE_TEMPLATE: Final = "rerun_note.md"` and give `gates_park` a keyword `commit_path: str | None = None`. When `writer` is true, `reason` is `QUESTIONS_OUTCOME` and `under_clause` is false, raise `ValueError("a questions park without the clause needs the commit path")` if `commit_path` is `None`. Otherwise set `detail` to the rendered note, a blank line, then the question sections:

   ```python
   if writer and reason == QUESTIONS_OUTCOME and not under_clause:
       if commit_path is None:
           raise ValueError("a questions park without the clause needs the commit path")
       note = _render(
           gates_template(RERUN_NOTE_TEMPLATE),
           {"gate_round": str(gate_round), "commit_path": commit_path},
       )
       detail = f"{note}\n\n{detail}"
   ```

   Place it directly after the `detail = _detail(…)` call. Add the note and the new `ValueError` to the module docstring's rule.

3. In `records/gate_lane.py`, add beside `gate_log_path`:

   ```python
   def gate_commit_path(state_dir: str, branch: str, gate_key: str, j: int) -> str:
       return (
           gate_lane_dir(Path(), state_dir, branch) / f"{gate_label(gate_key, j)}.commit"
       ).as_posix()
   ```

   In the module docstring, name `gate_commit_path` beside `gate_log_path`: it is the repo-relative `<label>.commit` in the same lane, for the same label.

4. In `host/run_gates_run.py` → `_gates_park`, pass `commit_path=str(request.worktree / gate_commit_path(state_dir, branch, TASK_GATE_KEY, j))`. The path is absolute so that the user of a local run deletes the file in the run's own checkout. A job's question is posted to GitHub with the same text, runner path included, and the note's last paragraph tells that reader to ignore the path.

5. Tests:
   - `devscene-flow-host/tests/test_gates_parks.py`: `_writer_questions` passes `commit_path="/run/harness-runs/test_run_logs/feat_x/task_round_1.commit"`. The no-clause case expects the whole rendered note, its GitHub job paragraph included, between the "escalated at" line and `## Q1`. The under-clause case stays byte for byte as it is. `test_writer_text_holding_the_end_marker_is_never_inlined` calls `gates_park` directly: pass it the same `commit_path`, and add the rendered note to its expected body between the "escalated at" line and `## Q1`. Add a case for the new `ValueError`.
   - `devscene-flow-host/tests/test_run_gates_run.py` → `test_a_writer_questions_stop_with_no_index_parks_without_the_index_line`: also assert that the question contains `str(worktree / "harness-runs/test_run_logs/feat_x/task_round_1.commit")`.
   - `devscene-flow-host/tests/test_gate_lane.py`: one literal case for `gate_commit_path`, beside `gate_log_path`'s.

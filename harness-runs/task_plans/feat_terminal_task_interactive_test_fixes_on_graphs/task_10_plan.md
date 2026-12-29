### Task 10 — Hold the fixes to what the session's steps leave

**Goal:** Prove that, for the same list and the same answers of the agents, the flow host leaves the ticks, commits and ledger entries that the session's own steps leave today, and state each difference.

**Depends on:** Task 8, whose `drive_session(fixes=…)` plays one implementer per finding and whose `answers` give any other return; Task 9, which removed the hand-over. The flow host commits each finding as `fix: QA finding <K> — <title>` with its work and the round's list.

### Targets

- `devscene-flow-host/tests/test_terminal_tests_agreement.py`

**Work:**

- [ ] State in the header that the fixes are now held here too, and where the literals come from: `plugin/instructions/unit_loop_core.md` → `## The unit loop` with row `E.3`, and, as the file's history holds it from when the session made the fixes, `plugin/instructions/plan_orchestration_instructions_autonomous.md`. Task 18 deletes that file, so cite it as history.
- [ ] Bring the three-round case and the case of the question after the third failed round in line: the same commits in the same order as before, each finding its own commit in the list's order, and no dev server alive at any moment an implementer is out.
- [ ] Add a case with a finding over two layers, which is one commit, and a finding closed without a fix, whose commit body reads `record disposition of Finding <K> — <cause>`, the cause taken from the file the list points at.
- [ ] Assert each difference and list it in the header:
  - a file uncommitted before the fixes, the user's or a cut tester's, stays out of the fixes' commits, where the session's took every changed file;
  - a commit is pushed in a step of its own, and a push that fails or is held is asked about, where the session went on;
  - a finding whose implementer changed no work file goes out again, twice at most, before the run asks;
  - there is no dispatch-additions commit.

  Use an existing case for a difference where one already shows it.
- [ ] Add no case for a behaviour of the loop that `test_terminal_implementation_agreement.py` or `test_terminal_reviews_agreement.py` proves for every row, such as an unusable return, and say so in the header.

**Verification:**

- `test_terminal_tests_agreement.py` passes.
- Each difference in the header names the case that asserts it.

**Deviations from plan:**

- The plan says that a push that fails is asked about. It is not: `host/planning_functions.py` → `push_outcome` answers `pushed` for a failed push, notes it as an observation and goes on, as the session did. The header names a held push alone as the difference, and no case is added for a failed one.
- The plan says that a finding with no work goes out again "twice at most". The `redo` counter of `task_interactive_test_fixes.graph.json` has the cap 2 and counts commits that found no work, so the finding goes out twice in all, once more after the first time, and then the run asks. The case and the header say so.
- The case of the cut tester is renamed to `test_files_uncommitted_before_a_commit_stay_out_of_it`, since it now also holds the user's file and a tester's file outside the round's folder to stay out of the fix's commit.

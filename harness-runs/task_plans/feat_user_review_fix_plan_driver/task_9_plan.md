### Task 9 — Hold the fix-planning graph to the documents it duplicates

**Goal:** Make the agreement checks run on the new graph, so that a change to the core's folders, limit or prompts, or to the function table, fails a test until the graph follows.

**Depends on:**

- Task 1's core sections under `## Dispatch blocks`, and Task 2's graph.
- Task 4's `FIX_PLAN_FUNCTIONS` and function names in `host/fix_plan_functions.py`.
- Task 5's `FIX_PLANNING_FLOW`, node names and `<questions_ask>` binding name in `host/fix_plan_graph.py`.

**Where this task stops.** It changes the test support only. The phase table gets its row in Task 10, whose check 15 needs the `CORE_FOR_FLOW` row added here.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] Add the flow to `CORE_FOR_FLOW`, with `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`, and to `_FUNCTION_TABLES`. Add its four commit functions to `_OWED_PARK`, each owing `landed_wrong`. Checks 10, 11, 12 and 14 then run on it.
- [ ] Check 6, findings folders: this core has no Setup path table. For this flow, compare each gate's folder with the `findings_folder:` line of the block its own `promptSource` cuts, and the revision note with the core's `<revision_note>` path. Written back, `{review_round}` is `<N>` and the revision note's `{round}` is `<fix_round>`.
- [ ] Check 7, the cap: for this flow, the cap equals every number in the core's `` `fix_round − cap_base` has reached <n> ``, and `convergingFrom` equals the number in its `` `full` while `fix_round − cap_base < <n>` ``. A phrase that yields nothing is a finding, never a pass.
- [ ] Check 14, parks: an outcome bound to `<questions_ask>` resumes at `fix_plan_writer`, and only `push_question_lessons` binds it.
- [ ] In `test_core_agreement.py`, add the path constant `_FIX_PLANNING_GRAPH` beside `_REVIEW_SETUP_GRAPH`, and give `_real_graphs()` the entry `"user_review_fix_planning": load_graph_file(_FIX_PLANNING_GRAPH)`. The phase-table check ignores a graph no row names, so nothing changes yet; Task 10's row needs it there. Update the module docstring's list of graphs and the text of each check it changes.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes, with a case that the real graph agrees with the real documents.
- One planted case per new clause, asserting the exact violation: a folder that differs, a note path that differs, a cap of 4, a core without the cap phrase, a `convergingFrom` of 3, a question park resuming elsewhere, a commit node without `landed_wrong`.
- Every existing case passes with no change to what it expects.

**Deviations from plan:**

- Check 14 also requires `push_question_lessons`' `pushed` to bind `<questions_ask>`, and admits no other outcome of that node. The plan asked only that no other node binds it; without this, a question push rebound to `<ask>` resuming at itself passes every check and the writer never receives the answers.
- The cap phrase is matched as the core writes it, with the closing backtick after `cap_base`: `` `fix_round − cap_base` has reached <n> ``.

### Task 9 — Core agreement holds the skeptic review graph, its meta-review cap and its `PASS` question park

**Goal:** `devscene-flow-host/tests/core_agreement.py` runs its checks on `task_skeptic_review` as it runs them on `task_branch_review`, and two checks that today assume Phase B are generalised to the row's own meta-review: check 7 reads the cap from the meta node's own heading, and check 14 owes the `PASS` question park's edges.

**Depends on:**
- Task 1: `cli/templates/scripts/flows/task_skeptic_review.graph.json`, whose `generate` and `answer` route `pass_questions` to `<review_ask>` resuming at `answer`, and whose `meta` cuts `### C2.2 Meta-review the skeptic review`.
- Task 2: the core's `### C2.1` and `### C2.2` each carry exactly one fenced block, at column 0.
- Task 6: `host/entry_loop.py` → `PASS_QUESTIONS_OUTCOME` and `ReviewGenerator.verdicts`.
- Task 8: `host/loop_rows.py` → `SKEPTIC_REVIEW_FLOW` and `SKEPTIC_REVIEW_ROW` in `LOOP_ROWS` (the `rows` keyword's default).

**The two generalised checks.**
- **Check 7, the meta-review cap.** Today `_cap_violations` reads `` `>= <N>` `` from `GENERATOR_CORE` → `_META_STEP_HEADING`, hardcoded `### B.2 Meta-review the review plan`. Read it instead from the `### ` heading of `META_NODE`'s `promptSource` (`records/prompt_blocks.py` → `parse_prompt_source`), between that heading and the next `### `, so the skeptic row is held to `### C2.2`'s *"If `>= 5`"* and the branch review row to B.2's, as before. A meta node with no parseable `promptSource` is the existing *"yields no value … refusing to pass without it"* finding, its label naming the node. The finding text names the heading it read.
- **Check 14, the `PASS` question park.** On a row whose generator has `verdicts` and a `questions_origin`, `GENERATE_NODE` and `ANSWER_NODE` each owe a `PASS_QUESTIONS_OUTCOME` edge that binds `REVIEW_ASK_BINDING` resuming at `ANSWER_NODE`. Report a missing edge at `nodes.<id>.outcomes`, and an edge routed to a node, bound elsewhere or resuming elsewhere at `nodes.<id>.outcomes.pass_questions` (`harness-runs/lessons.md` → *"A static check guarding a 'must route to X' rule fails when the guarded outcome routes anywhere else or is missing"*). The existing `questions_push` clause is unchanged.

**Where this task stops.** The dev-time check and its suite. These belong to other tasks; do not edit their files:
- the phase-table row itself: Task 14 appends it to `PHASE_TABLES["task"]`. Before that, this task puts the skeptic graph into `test_core_agreement.py` → `_real_graphs()`. Without it, `phase_table_violations` (check 15) reports `phase-table: flow 'task_skeptic_review' has no graph to check` at `tables.task[5]` in `test_the_real_phase_table_agrees_with_the_real_template_and_graph`, `test_the_real_phase_table_agrees_with_unchanged_planted_documents` and `test_a_missing_template_block_refuses_to_pass` once the row lands. Until then the extra mapping entry is unread, because `phase_table_violations` looks up only the flows of the rows it is given;
- the literal checks: Task 10.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] `core_agreement.py`: add `SKEPTIC_REVIEW_FLOW` to `CORE_FOR_FLOW` (`plugin/instructions/unit_loop_core.md`), `LOOP_FLOWS`, `PROMPT_SOURCE_DOCUMENTS` (`(GENERATOR_CORE,)`) and `_FUNCTION_TABLES` (`entry_loop.FUNCTIONS`), each beside `BRANCH_REVIEW_FLOW`.
- [ ] Same file: implement both **generalised checks**, retiring `_META_STEP_HEADING` and `_META_CAP_LABEL` where nothing else reads them. Update the module docstring's check 7 and check 14 bullets and its opening list of graphs.
- [ ] `test_core_agreement.py`: add `_SKEPTIC_GRAPH = _FLOWS / "task_skeptic_review.graph.json"` beside `_BRANCH_GRAPH`, and add `"task_skeptic_review": load_graph_file(_SKEPTIC_GRAPH)` to `_real_graphs()` after `"task_branch_review"` (see **Where this task stops**). Add a case that the real `task_skeptic_review` graph agrees with the real documents (no finding), and one that unchanged planted copies of the documents yield no finding, as the branch review graph's two cases do.
- [ ] Same file, each over the real skeptic graph with one change: `generate`'s `pass_questions` routed to `commit_questions` is found at `nodes.generate.outcomes.pass_questions`; `answer`'s removed is found at `nodes.answer.outcomes`; one resuming at `generate` is found; and a planted `### C2.2` stating `>= 4` is found at `counters.iteration.cap`, its text naming `### C2.2 Meta-review the skeptic review`. Every expected value is a literal.
- [ ] Same file: the existing meta-cap case for the branch review graph still finds B.2's planted cap, its expected text updated only where the finding now names the heading it read.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes.
- `grep -n "_META_STEP_HEADING" devscene-flow-host/tests/core_agreement.py` finds nothing, or only a use the new check still needs.

**Deviations from plan:**
- Two existing cases changed that the Work list does not name; both follow from the plan's own spec. `test_the_setup_flow_lists_the_screen_document` asserts the whole `PROMPT_SOURCE_DOCUMENTS` mapping, so it now carries the `task_skeptic_review` entry. `test_a_meta_node_with_no_prompt_source_is_found` now also expects check 7's `cap-matches-core: node 'meta' promptSource `>= <N>` yields no value; refusing to pass without it` at path `""`, before check 16's finding, because a meta node with no `promptSource` is the *"yields no value"* finding by **The two generalised checks** → check 7.
- **Assumption:** check 14's `pass_questions` clause skips a missing `generate` or `answer` dispatch node, because check 16 already reports it at `nodes`. Reversible: one more `nodes` finding if wanted.
- B.2's meta-cap cases (`test_a_meta_cap_the_core_does_not_state_is_found`, `test_a_removed_meta_cap_phrase_refuses_to_pass`) needed no text change: their expected text already named `### B.2 Meta-review the review plan`, the heading now read from the meta node.

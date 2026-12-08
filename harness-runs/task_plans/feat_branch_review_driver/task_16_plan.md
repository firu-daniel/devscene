### Task 16 — Core agreement holds the branch review graph and its meta-review

**Goal:** `devscene-flow-host/tests/core_agreement.py` runs its checks on `task_branch_review.graph.json`, and its checks learn the meta-reviewed generator. The `meta` node's prompt is cut from the core like `generate`'s. `answer` and `revise` are template-built. The meta counter's cap is the core's. The only edge into `<review_ask>` is `questions_push`'s `pushed`, and it resumes at `answer`. It applies `harness-runs/lessons.md` → *"A static check guarding a 'must route to X' rule fails when the guarded outcome routes anywhere else or is missing"*.

**Depends on:**
- Task 1: the shipped graph, `cli/templates/scripts/flows/task_branch_review.graph.json`.
- Task 9: `tests/entry_loop_graph.py` → `QUESTIONS_PUSH_NODE`, and `entry_loop_graph(…, meta_review=…)` for planted graphs.
- Task 7: `host/entry_loop.py` → `ANSWER_NODE`, `REVISE_NODE`, `META_NODE`, `META_FLIP_NODE`, `META_COUNTER`, `REVIEW_ASK_BINDING`, `COMMIT_QUESTIONS`, `FLIP_META_ENTRY` and `MetaReview`.
- Task 15: `host/loop_rows.py` → `BRANCH_REVIEW_FLOW` and `CODE_REVIEW_ROW`, whose generator has a `meta`.
- Task 2: `### B.2 Meta-review the review plan` step 1's dispatch block, moved to a column-0 fence. `read_prompt_blocks` finds exactly one block there only after Task 2's edit, so check 10 on `META_NODE` and the clean case pass only once Task 2 has landed.

**The core's facts the checks hold to** (`plugin/instructions/plan_orchestration_instructions_core.md`):
- `### B.1 Generate the review plan` and `### B.2 Meta-review the review plan` each carry one fenced block.
- B.1's block names `<branch>`, `<story_path>`, `<task_prompt_path>`, `<per_task_findings_root>`, `<code_review_path>` and `<code_review_findings_dir>`.
- B.2's block names `<code_review_path>`, `<code_review_findings_dir>`, `<story_path>`, `<review_plan_review_folder>` and `<meta_review_index>`.
- B.2's loop escalates at `` `>= 5` ``.

**Where this task stops.** These belong to other tasks:
- the `## Setup` table, the core and the graph: Tasks 2 and 1, which this task never edits;
- the literal agreement of the revision and answer templates and the park origin: Task 17's separate suite;
- the phase table, so check 15: Task 19.

The checks' existing behaviour on the four existing graphs is unchanged.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] Register the flow:
  - `CORE_FOR_FLOW[BRANCH_REVIEW_FLOW]` is `plugin/instructions/unit_loop_core.md`, as for the other three loop flows. Check 7 reads `` `iteration >= <N>` `` from `### Per-unit review step` of `CORE_FOR_FLOW[flow]`, and only `unit_loop_core.md` carries that heading. The orchestration core has none, so mapping the flow there would fail check 7 on the shipped graph;
  - `BRANCH_REVIEW_FLOW` joins `LOOP_FLOWS`;
  - `_FUNCTION_TABLES[BRANCH_REVIEW_FLOW]` is `entry_loop.FUNCTIONS`;
  - `PROMPT_SOURCE_DOCUMENTS[BRANCH_REVIEW_FLOW] = (GENERATOR_CORE,)`, as for the architecture flow. The orchestration core is reached through this mapping, so the `generate` and `meta` `promptSource`s naming it are accepted.

  `tests/test_core_agreement.py` loads the shipped graph beside the others and asserts no violation on it.
- [ ] Check 16 `loop-dispatch`, for a generator row with a `meta`: `META_NODE` dispatches `meta.agent` and declares a `promptSource`, and check 10 then runs on it. `ANSWER_NODE` and `REVISE_NODE` dispatch the generator's agent and declare none. A missing node is reported at `nodes`, a wrong agent or source at the node's path, as `generate` is today.
- [ ] Check 17 `generate-tokens`:
  - every `<…>` token in the block `generate` cuts is one the builder renders: `<default_branch>`, `<branch>`, or a generator token. Every generator token occurs in it. The old *"`<default_branch>` occurs"* clause becomes this two-way clause, so B.1's block, which has no `<default_branch>`, passes;
  - for a `meta`, the same two-way clause over `META_NODE`'s block with `<branch>`, `<meta_review_index>` and `meta.tokens`;
  - each `meta.tokens` template written back equals its `## Setup` cell, reported at `rows.<flow>.meta.tokens.<name>`.
- [ ] Check 7 `cap-matches-core`: for a generator row with a `meta`, `counters.<META_COUNTER>.cap` equals every integer of `` `>= <N>` `` in `GENERATOR_CORE` → `### B.2 Meta-review the review plan`, up to the next `### `. The clause reads `GENERATOR_CORE` by name, never `CORE_FOR_FLOW[flow]`, which is `unit_loop_core.md` for this flow. No phrase found is a finding. The existing `counters.iteration` clause still reads `CORE_FOR_FLOW[flow]` → `### Per-unit review step`, unchanged. Check 14 `function-park-resumes`:
  - `COMMIT_QUESTIONS` and `FLIP_META_ENTRY` owe a `landed_wrong` edge;
  - a binding edge to `REVIEW_ASK_BINDING` must resume at `ANSWER_NODE`, reported at the edge's path;
  - on a row whose generator has `questions_origin`, `QUESTIONS_PUSH_NODE`'s `pushed` outcome must be that edge, reported at `nodes.questions_push.outcomes.pushed`, or at `nodes.questions_push.outcomes` when missing;
  - every other interrupt edge still resumes at its own node.

  Restate the module docstring's check bullets.
- [ ] `tests/test_core_agreement.py`: one planted case per new clause. Each copies the shipped graph's document with one change and asserts the exact violation path and reason:
  - `meta` with no `promptSource`;
  - `answer` carrying one;
  - a token missing from a block, and a stray unrenderable token;
  - the meta cap 4;
  - `questions_push`'s `pushed` going to `pick`;
  - the `<review_ask>` edge resuming at `generate`;
  - `commit_questions` without `landed_wrong`.

  Plus the clean case on the shipped graph.

  - **Deviations from plan:** Per the answered escalation `harness-runs/clarifications/feat_branch_review_driver/answer_1.md`, which Tasks 1, 9 and 10 already applied, there is no `meta` counter: the shipped graph's `meta` `FAIL` increments `iteration`. Check 7's meta clause therefore compares `counters.iteration.cap` (`ITERATION_COUNTER`), not `counters.<META_COUNTER>.cap`, with B.2's `` `>= 5` ``, and the planted "meta cap 4" case sets `counters.iteration.cap` to 4, so it is found twice: once at `### Per-unit review step`, once at `### B.2`. `META_COUNTER` is not imported.
  - **Deviations from plan:** Check 17's "every `<…>` token" reads lower-case placeholders, `<[a-z_]+>`, only. B.1's block carries `finding_<N>.md`, which `LoopPromptBuilder` leaves literal ("every other `<…>` stays literal"), so a clause over every `<…>` would fail B.1, which the plan requires to pass.
  - **Deviations from plan:** The four planted cases that move or remove `questions_push`'s `pushed` also route `generate`'s `questions` to `answer`. Without that second change `answer` is unreachable and `load_graph` refuses the mutant (`reachable-from-start: node 'answer' is not reached from start 'generate'`). No agreement check reads that route.
  - **Assumption:** A graph with no `questions_push` function node on a row with `questions_origin` is reported at `nodes`, as check 16 reports a missing dispatch node. The plan names only the missing-edge and wrong-edge paths. This is reversible: it is one `Violation` path in `_question_park_violations`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes, the existing cases unchanged.
- The shipped `task_branch_review.graph.json` produces no violation from `core_agreement_violations`.

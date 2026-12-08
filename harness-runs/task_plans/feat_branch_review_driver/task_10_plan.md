### Task 10 — Build the meta-review, revision and answer prompts, and read the branch reviewer's returns

**Goal:** `host/loop_prompts.py` builds every prompt a meta-reviewed generator row dispatches, and `EntryLoopExecutor` reads those agents' returns. Prompts are cut from the core where the core fences them, and rendered from `loop_templates/` files where it does not (`harness-runs/lessons.md` → *"A text template a program renders … ships as its own file of package data"*). Every heartbeat the core prints, and the Pass 2 counts it passes on, are narrated (`harness-runs/lessons.md` → *"A port keeps every output the original produced"*).

**Depends on:**
- Task 7, for `ReviewGenerator.phase`, `.meta`, `.questions_origin` and `.review_noun`; for `MetaReview(agent, step, entry, folder, tokens)`; for `ANSWER_NODE`, `REVISE_NODE`, `META_NODE`, `META_COUNTER`, `RETURNED_OUTCOME` and `QUESTIONS_OUTCOME`; and for `review_findings_dir`.
- Task 6, for `records/review_park.py` → `ReviewParkPair(index, question, answer)`.
- Task 9, for a graph with a `meta` node, through `entry_loop_graph(…, meta_review=…)`, for the tests.
- Task 2, for `### B.2 Meta-review the review plan` step 1's dispatch block, moved to a column-0 fence. `records/prompt_blocks.py` → `read_prompt_blocks` finds exactly one block under that heading only after Task 2's edit, and the `meta` prompt is cut from it.

**The core's prompts, restated** (`plugin/instructions/plan_orchestration_instructions_core.md`):
- B.1's block, under `### B.1 Generate the review plan`, carries `<branch>`, `<story_path>`, `<task_prompt_path>`, `<per_task_findings_root>` and `<code_review_path>` / `<code_review_findings_dir>`.
- B.2's block carries `<code_review_path>`, `<code_review_findings_dir>`, `<story_path>`, `<review_plan_review_folder>` and `iteration: <meta_review_index>`. `<meta_review_index>` is the folder's next free `review_<n>.md` index, never the loop counter.
- B.2's FAIL re-dispatch: `Adjust the code-review index at <code_review_path> and the per-finding files in <code_review_findings_dir> per findings at <findings_file>.`, `<findings_file>` being `` `review-plan-reviewer.findings_file` `` verbatim.
- The answer re-dispatch (`plugin/agents/branch-reviewer.md` → **Re-dispatch with answers.**): `Adjust the code-review index at <code_review_path> and the per-finding files in <code_review_findings_dir> per the answers to your questions. Park answer: <question_file> + <answer_file>.`, several pairs joined by `; `, every path repo-relative.
- The heartbeats: `[B · review-plan · iter <i>]`, `[B · review-plan · answers]` and B.1's pass-through of `carried_over` / `skipped_covered` / `skipped_stale`.

**Where this task stops.** The rest belongs to later tasks:
- which pairs are pending, and marking them delivered: Task 12's `ReviewAnswers`, reached here only as the `answer_pairs` callable;
- choosing the entry: Task 11;
- writing the park from the recorded questions: Task 14;
- composing the builder and the executor: Task 13;
- the static checks holding the two templates to the core and to `branch-reviewer.md`: Task 17.

Rows with no `meta` keep their prompts and narration byte for byte.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_templates/review_revision.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/loop_templates/review_answers.md` (new)
- `devscene-flow-host/tests/test_loop_prompts.py`

**Work:**

- [ ] Templates, each one line plus its trailing newline:
  - `review_revision.md`: `Adjust the <review_noun> index at <index_path> and the per-finding files in <findings_dir> per findings at <findings_file>.`
  - `review_answers.md`: `Adjust the <review_noun> index at <index_path> and the per-finding files in <findings_dir> per the answers to your questions. Park answer: <park_pairs>.`

  Add the constants `REVIEW_REVISION_TEMPLATE` and `REVIEW_ANSWERS_TEMPLATE`. Add a `ReviewMemory`, one drive long: `record_findings(path)` / `findings() -> str | None`, the last meta `FAIL`'s findings file, and `record_questions(items)` / `questions() -> tuple[str, ...]`, the last `branch-reviewer` return's questions.
- [ ] `LoopPromptBuilder` gains `review: ReviewMemory | None = None` and `answer_pairs: Callable[[], Sequence[ReviewParkPair]] = lambda: ()`.
  - For a generator with `meta`, construction also cuts the one fenced block under `META_NODE`'s `promptSource`, with the same refusals as `_generate_block`.
  - A `META_NODE` dispatch of `meta.agent` renders that block with `meta.tokens`, `<branch>` and `<meta_review_index>` = `next_review_index(repo_root / <rendered meta.folder>)`.
  - A `REVISE_NODE` dispatch of the generator's agent renders `review_revision.md` with `review_noun`, `index_path` = the rendered index, `findings_dir` = `review_findings_dir(index)` and `findings_file` = `review.findings()`. A `None` there is a `ValueError`.
  - An `ANSWER_NODE` dispatch renders `review_answers.md` with `park_pairs` = each `answer_pairs()` pair as `<question> + <answer>`, joined by `; `. An empty result is a `ValueError`.
  - The `generate` prompt now also renders `<branch>`.
  - The builder's `notes` for `generator.label` is appended after `generate`'s and `answer`'s prompts only.
- [ ] `EntryLoopExecutor` gains `review: ReviewMemory | None = None`, and treats `GENERATE_NODE`, `ANSWER_NODE` and `REVISE_NODE` of the generator's agent, and `META_NODE` of `meta.agent`, as generator-side dispatches.
  - It narrates `[<phase> · <generator.step> · iter <meta>]` for `generate` and `revise` on a meta row, `[<phase> · <generator.step> · answers]` for `answer`, and `[<phase> · <meta.step> · iter <meta>]` for `meta`. `<phase>` is `generator.phase or row.row`, `<meta>` is `counters[META_COUNTER]`, and each line ends ` → <agent>`.
  - A non-meta row's `generate` keeps today's narration and checks.
- [ ] On a meta row, the `branch-reviewer` `Completed`:
  - `RETURNED_OUTCOME` whose return document's `index_path`, made repo-relative, is not the rendered index, or names it unwritten, is `Failed("agent", …)` worded as today's `FAIL` checks. Read the document through the `documents` callable.
  - When the document carries all three of `carried_over`, `skipped_covered` and `skipped_stale`, narrate `<phase>: Pass 2 reconciliation: carried_over <a>, skipped_covered <b>, skipped_stale <c>`.
  - A non-empty `questions` list is recorded in `review` and returned as `Completed(QUESTIONS_OUTCOME, result.detail)`.

  The `review-plan-reviewer` `FAIL` with a blank `detail` is `Failed("infra", "FAIL carries no findings_file")`; otherwise `review.record_findings(detail)` verbatim. Restate the module docstring's rule bullets.
- [ ] `tests/test_loop_prompts.py`, with a meta row planted in the test and the real core read under the repository's `plugin/` (read-only input), every expected prompt a literal:
  - the `generate` and `meta` prompts with their tokens filled, including `<meta_review_index>` past a planted `review_0.md`;
  - the revision prompt naming the recorded findings file, and its `ValueError` with none;
  - the answer prompt joining two pairs with `; `, and its `ValueError` with none;
  - the executor's narration lines, the `returned` → `questions` conversion with the memory recorded, the Pass 2 line, the wrong-`index_path` failure, and the meta `FAIL` recording;
  - one case that `ARCHITECTURE_ROW`'s `generate` prompt is unchanged.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_prompts.py` passes.
- `ls devscene-flow-host/src/devscene_flow_host/host/loop_templates/` lists both new files, and the wheel picks them up as it does the existing templates (`devscene-flow-host/pyproject.toml` → `[tool.hatch.build.targets.wheel]`).
  - **Deviations from plan:** Per the answered escalation `harness-runs/clarifications/feat_branch_review_driver/answer_1.md`, which Tasks 1 and 9 already applied, there is no `meta` counter: `<meta>` in the narration is the `iteration` counter, the one the shipped `task_branch_review.graph.json`'s `meta` `FAIL` increments, and `META_COUNTER` is not imported. `answer` narrates `[<phase> · <generator.step> · answers · iter <i>] → <agent>`, matching that ruling's `answer` heartbeat, not `[<phase> · <generator.step> · answers]`.
  - **Assumption:** A writer's `returned` whose document has no string `index_path` is `Failed("infra", "returned carries no index_path")`, as a `FAIL` with no `findings_file` is today. The plan does not cover this case. The wording is reversible in one line.
  - **Assumption:** The questions memory is overwritten on every `returned` that passes the index checks, including with `()` when it has none, so `questions()` is always the last return's. An executor or builder with `review=None` records nothing.
  - **Assumption:** The meta row the tests plant uses `phase="Bp"`, so the narration shows `<phase>` coming from `generator.phase` rather than `row.row`. Task 15 sets the real row.

### Task 18 — `run_engine` holds an undelivered review answer and drives the branch review row end to end

**Goal:** On a park, `host/engine_run.py` → `_held` also names the review-question pairs still pending for a meta-reviewed row's index. The watcher then leaves them at the top level for the next drive (`docs/watcher.md` → `hold_driver_held`), as `harness-runs/lessons.md` → *"An answered park is archived only once the unit it rules on has landed"* requires. A new end-to-end suite then drives the `task_branch_review` row through `run_engine` with the agent runner stubbed, along each route this branch settled.

**Depends on:**
- Task 15: `LOOP_ROWS[BRANCH_REVIEW_FLOW] = CODE_REVIEW_ROW`.
- Task 1: the shipped graph.
- Tasks 7–14: the functions, prompts, entry, answers, wiring and exits.
- Task 6: `records/review_park.py` → `pending_review_answers(repo_root, state_dir, branch, index_path)`.

The suite passes its own `table` on `EngineRequest`, so it does not wait for Task 19's `PHASE_TABLES` row.

**The routes, restated.**
- **Clean review.** `generate` (`branch-reviewer`, `returned`, no questions) → `meta` (`review-plan-reviewer` `PASS`) → `commit_review` — the index, its findings folder and the meta folder, with `Bg` ticked → `meta_flip` (`Bm`) → `review_push` → `pick` over the index's findings, one `review_item` commit each → `close` (`C`) → hand-off `next: C2g` on a ledger whose `C2g` is the next open entry.
- **Meta FAIL.** `meta` `FAIL` → `revise`, whose prompt names the meta findings file → `meta` again. The second meta-review file is `review_1.md`.
- **Question park.** A return with questions → `commit_questions` — the index committed, `Bg` still `[ ]` → `questions_push` → a park whose file carries `Phase B review questions` and `Review park: <index>`; kind `park`. After an answer file is written, the next drive enters at `answer`, whose prompt ends ` Park answer: <q> + <a>.`, then `meta` → … → hand-off. The pair's index is on that drive's `consumed`.

**Where this task stops.** It changes `_held` and adds one suite. The phase table is Task 19's; the README and docs are Tasks 20 and 22. Do not edit `tests/test_engine_run.py`: Task 19 owns it, for the cases that pin the table's hand-off.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → `_held` and the module docstring's `held` sentence
- `devscene-flow-host/tests/test_branch_review_drive.py` (new)

**Work:**

- [ ] `_held`: for each `LOOP_ROWS` row with a generator carrying `questions_origin`, whose graph is in `request.graphs`, add the `index` of every `pending_review_answers` pair over the rendered index, less `consumed`. Keep today's `UnitAnswers` half. The result stays sorted ascending. Restate the docstring's `held` sentence to name both kinds.
- [ ] `tests/test_branch_review_drive.py`, opening with *"The rule this file exists to enforce"*. It builds its fixture as `tests/test_engine_run.py` does, read for its helpers and imported where it exports them:
  - a `git init` run copy under `tmp_path`, a planted ledger with planning, `A`, `A1.5g`/`A1.5f` `[-]` and `A2g`/`A2f` `[x]`, and `Bg`, `Bm`, `C` `[ ]`;
  - the suite's fake `claude` scenario per node, and fake commit and push wrappers;
  - a `table` holding only the branch review `Phase`.
- [ ] Case: the clean review route above, asserting the ledger's three ticks, the commit order the fake wrapper recorded, and `next_entry == "C2g"`.
- [ ] Cases:
  - the meta FAIL route, asserting the `revise` prompt and `review_1.md`;
  - the question-park route over two drives, asserting the park file's whole text, `Bg` `[ ]` after the first drive, the `answer` prompt, and `consumed` after the second;
  - a drive that parks with a delivered but unlanded answer — a `blocker` at `meta` after `answer` — whose `held` names the pair.
- [ ] Case: an untracked index planted before the first drive is removed before `generate`, and a committed one is kept.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_branch_review_drive.py` passes.
- No case asserts a duration, and every expected text is a literal written from the routes above (`.claude/context/devscene-flow-host.md` → `## Tests — what "done" means here`).

**Deviations from plan:**
- The earlier meta FAIL blocker (a fix iteration with no findings file at the first implementer dispatch after a meta `FAIL`) was fixed by hand in commit 99566fa9: `meta`'s `PASS` edge in `cli/templates/scripts/flows/task_branch_review.graph.json` carries `"reset": "iteration"`, mirrored in `tests/entry_loop_graph.py` → `_meta_generator_nodes` (`harness-runs/clarifications/feat_branch_review_driver/answer_2.md`).
- Per the same answer, the revise prompt's findings path is settled within this task, outside its two targets: `host/loop_prompts.py` → `EntryLoopExecutor._meta` now records a meta `FAIL`'s `findings_file` repo-relative when it sits under the root (the docstring rule restated). `tests/test_loop_prompts.py`'s `test_a_meta_fail_records_its_findings_file_verbatim` became `…_repo_relative`, with a new case keeping a path outside the root verbatim, and the header says so. `LoopPromptBuilder` is unchanged.
- The plan's one untracked/committed-index case is two functions, `test_an_untracked_index_is_removed_before_generate` and `test_a_committed_index_is_kept_before_generate`.
- The suite's fake commit wrapper is a Python script planted from the `_COMMIT` constant, behind a bash shim at `bin/commit-on-branch.sh` (the host runs the wrapper with `bash`), rather than `tests/test_engine_run.py`'s bash `_WRAPPER`. That module exports no helper, and its wrapper has no `--extra` and no review-park commit. The `table` `Phase` narrates `[review-drive] ` as a placeholder until Task 19 sets the row's prefix.

### Task 13 — Drive the skeptic review row end to end along every route

**Goal:** A new suite, `devscene-flow-host/tests/test_skeptic_review_drive.py`, drives `host/engine_run.py` → `run_engine` over the `task_skeptic_review` row along each route Phase C2 settled, with the agent runner stubbed, as `tests/test_branch_review_drive.py` drives the branch review row.

**Depends on:**
- Task 1: the graph `cli/templates/scripts/flows/task_skeptic_review.graph.json`.
- Task 6: the reader — `PASS` / `FAIL` with `index_path`, `questions` on an index-writing return, `pass_questions` on a `PASS` with questions, `<agent> PASS left <index> on disk` at `generate` or over an untracked index at `answer`, and an `answer` `PASS` over a git-tracked index read as `FAIL` (or `questions` when it carries some).
- Task 8: `host/loop_rows.py` → `SKEPTIC_REVIEW_FLOW`, `SKEPTIC_REVIEW_ROW` (index `state/skeptic_reviews/feat_x_skeptic_review.md` under a `stateDir` of `state`, meta folder `state/skeptic_review_plan_reviews/feat_x/`, origin `Phase C2 review questions`).
- Task 11: `_held` holds a row's review pairs only while its generating entry is open.
- Task 12: an untracked index is removed before an `answer` entry as before `generate`.

The suite passes its own `table`, `(Phase(SKEPTIC_REVIEW_FLOW, ("C2g", "C2m", "C2f"), "[skeptic-drive] "),)`, so it runs before Task 14 adds the row to `PHASE_TABLES`; it imports nothing from `host/phases.py` but `SETUP_TABLES`, `Phase` and `table_graph_files`.

**The routes, each one case** (the ledger plants planning, `A`, the implemented-branch reviews and `Bg`, `Bm`, `C` resolved; `C2g`, `C2m`, `C2f`, `E`, `G`, `D` open):
1. **Clean pass.** `generate` returns a question-free `PASS`: no review commit and no meta-review dispatch; `C2g`, `C2m`, then `C2f` each ticked by its own ledger-flip commit, in that order; narrated `LOOP_PASSED_LINE`; the drive hands off `E`.
2. **Fail, meta pass, fix.** `generate` returns `FAIL` with the index and one finding; `meta` passes; `commit_review` commits with `--flip C2g` and `--extra state/skeptic_review_plan_reviews/feat_x/`; `meta_flip` ticks `C2m` alone; the finding lands in one `review_item` commit; `close` ticks `C2f`; hand-off `E`. A meta `FAIL` variant dispatches `revise` with C2.2's revision sentence naming the meta findings file repo-relative, and the second meta-review is told `iteration: 1`.
3. **Fail with questions.** The index is committed with no `--flip`, pushed, and the park opens `Phase C2 review questions` with `Review park: state/skeptic_reviews/feat_x_skeptic_review.md`, raised by `task_skeptic_review questions_push`; `C2g` stays `[ ]`. Answered, the next drive enters at `answer`, whose prompt ends ` Park answer: <q> + <a>.`, then `meta`, and the review's commit consumes the pair.
4. **Pass with questions.** No commit and no push; the park, raised by `task_skeptic_review generate`, carries the same origin and `Review park:` line; `C2g` stays `[ ]`. Answered, the next drive enters at `answer`; a question-free `PASS` ticks `C2g`, `C2m`, `C2f` and names the pair on `consumed`. A third drive dispatches nothing and hands off `E`. A variant where the answer returns `FAIL` with an index reaches `meta`, and the review's commit consumes the pair.
5. **A `PASS` over the committed index.** After route 3's park is answered, the answer adds no finding and returns a question-free `PASS` with the committed index still on disk. The reader takes it as `FAIL` (Task 6), so the next dispatch is `meta` over that index. No escalation park is written, and `C2g` is not ticked before the meta-review. On a meta `PASS`, `commit_review` commits with `--flip C2g` and `--extra state/skeptic_review_plan_reviews/feat_x/`, and that commit consumes the pair (`consumed` names it, `held` does not). `meta_flip` ticks `C2m`, the committed finding lands in one `review_item` commit, `close` ticks `C2f`, and the hand-off is `E`. A variant where the answer's `PASS` carries questions goes to `commit_questions` and parks again with `Phase C2 review questions`, `C2g` still `[ ]`.

**Where this task stops.** A new test file only. These belong to other tasks; do not edit their files:
- the phase table row and the suites that hand off past it: Task 14;
- `tests/test_branch_review_drive.py`, which is not edited.

### Targets

- `devscene-flow-host/tests/test_skeptic_review_drive.py` (new)

**Work:**

- [ ] Build the harness as `tests/test_branch_review_drive.py` builds its own — read it — planting the configuration, the ledger recording `drive_scripts.py` → `run_digest` of the setup and skeptic graphs, the commit-wrapper shim, `fake_planning_agent.py` returns that write the index and finding files a `FAIL` names, and the clarification pairs, all under `tmp_path` in a git repository on the run branch. Copy what it needs into this file; import only the suite's support modules (`drive_scripts.py`, `fake_planning_agent.py`, `round_fixtures.py`), never another test module.
- [ ] Routes 1 and 2 as cases, asserting the wrapper calls, the ledger lines, the agents dispatched in order, the dispatch prompts and the hand-off.
- [ ] Routes 3 and 4 as cases, each over two or three drives, asserting the question file's text, its `Raised by:` line, `C2g`'s mark after the park, the answer prompt, `consumed` and `held`.
- [ ] Route 5 as a case over three drives (the `FAIL`-with-questions park, the answer drive, the one after), asserting that no escalation park file is written, that the agents run in the order `skeptic-reviewer` (`generate`), `skeptic-reviewer` (`answer`), `review-plan-reviewer` (`meta`), the implementer, that `commit_review`'s wrapper call carries `--flip C2g`, that the pair is consumed by that commit, and that `C2g`, `C2m` and `C2f` tick in that order. Its questions variant asserts the second park and `C2g` still `[ ]`.
- [ ] A module docstring opening *"The rule this file exists to enforce"*, listing the routes, stating that every expected value is a literal written from this plan's routes, `loop_templates/` and the core's C2.1 / C2.2 blocks, never taken from the code under test, and naming what it deliberately leaves to `tests/test_loop_run.py`, `tests/test_loop_exits.py` and `tests/test_engine_run.py` (the meta cap, a held or failed push, the phase table).

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_skeptic_review_drive.py` passes, every route a case.
  - **Deviations from plan:** `## Where this task stops` limits this task to the new test file. Per the answered escalation (`harness-runs/clarifications/feat_skeptic_review_driver/answer_1.md`), the targets now also cover `devscene-flow-host/src/devscene_flow_host/host/commit_points.py` and `devscene-flow-host/tests/test_commit_points.py`. `_FLIPPABLE_ENTRIES` gains `*SKEPTIC_REVIEW_ENTRIES` after `*BRANCH_REVIEW_ENTRIES`. The `ValueError` message lists `Bg, Bm, C2g, C2m, C2f or C`. The two unknown-entry message checks now expect that message, and the new case `test_each_skeptic_review_entry_is_flipped` shows that `C2g`, `C2m` and `C2f` each flip. `cli/dist/python/` was not touched by hand.

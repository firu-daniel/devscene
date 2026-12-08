### Task 1 — Ship the `task_branch_review` graph and its `OUTER_LOOP_SCRIPTS` row

**Goal:** Add the graph the run driver will walk for Phases B and C — `cli/templates/scripts/flows/task_branch_review.graph.json`, flow `task_branch_review` — and ship it into an adopter's `<scriptsDir>/flows/` beside the other five graphs.

**What the graph is, and the rules it carries.** Phases B and C are one graph, never two rows. `branch-reviewer` writes the code-review index at `generate`; `review-plan-reviewer` meta-reviews it at `meta`, and a meta `FAIL` re-dispatches the writer at `revise` under a cap of 5. Every `branch-reviewer` return carrying questions goes to `commit_questions`. That node commits the index with B.3's call and no tick, then `questions_push` pushes it, then the run parks through the `<review_ask>` binding, resuming at `answer`. A remote job's resume must find the index, so the commit and the push come first. A meta `PASS` commits the index and the meta-review findings, carrying the `Bg` tick, at `commit_review`. `meta_flip` then ticks `Bm` alone, `review_push` pushes, and the per-entry loop walks row `C` over the code-review index with no per-unit review. Phase B always writes an index, so there is no clean-pass route and no `flip_review_entry`. Every function node routes `error` and `landed_wrong` to `<ask>` resuming at itself, as `harness-runs/lessons.md` → *"A failed deterministic step … parks so that answering it re-runs that step alone"* requires.

**Where this task stops.** It writes data and one shipped-table row. Nothing loads the graph until Task 19 adds its row to `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES`. These belong to other tasks; do not edit their files:
- the functions `commit_questions` and `flip_meta_entry`, and the constants `ANSWER_NODE`, `REVISE_NODE`, `META_NODE`, `META_FLIP_NODE`, `META_COUNTER` and `REVIEW_ASK_BINDING`: Task 7 (`host/entry_loop.py`);
- the test holding this file byte for byte to the canonical generator: Task 9;
- core agreement over the graph: Task 16;
- adding the file to `package.json` → `validate:graphscene-schema`: Task 21.

### Targets

- `cli/templates/scripts/flows/task_branch_review.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts` → `OUTER_LOOP_SCRIPTS`
- `cli/test/outer-loop-scripts.test.mjs` — the shipped-file list naming the `flows/` rows with mode `0o644`

**Work:**

- [ ] Write the graph as `cli/templates/scripts/flows/task_architecture_review.graph.json` is today — read it — with exactly these differences:
  - `"flow": "task_branch_review"`. The `description` is: `Phases B and C: one branch-reviewer dispatch writes the code-review index and review-plan-reviewer meta-reviews it, a FAIL re-dispatching the writer under a 5-iteration cap. Questions on a branch-reviewer return commit the index with no tick and push it, then park until answered; the answer re-dispatch returns to the meta-review. A meta PASS commits the index and the meta-review findings with the Bg tick, ticks Bm, then walks the per-entry loop over the code-review index's first [ ] finding with no per-unit review — one implementer dispatch per unit, one unit commit and a push — and, once no finding is open, the C ledger flip and its push.`
  - `vocabulary.outcomes`: after `"FAIL"`, append `"returned": {}` then `"questions": {}`.
  - `vocabulary.bindings`: insert `"<review_ask>": {"primitive": "interrupt", "resumeOutcome": "answered"}` right after `"<ask>"`.
  - `vocabulary.functions`: `pick_entry`, `advance_layer`, `commit_entry`, `push_branch`, `flip_row_entry`, `commit_review`, `commit_questions`, `flip_meta_entry` — that is, drop `flip_review_entry` and append the last two.
  - `"entries": ["generate", "answer", "meta_flip", "pick"]`; `"start": "generate"`; `counters` gains `"meta": {"cap": 5}` after `"redo"`.
- [ ] Replace the four generator nodes (`generate`, `commit_review`, `review_push`, `pass_flip`) with these nine, in this order, ahead of `pick`. `<esc>` is `{"binding": "<escalate>", "reason": <r>}` and `<ask:n>` is `{"binding": "<ask>", "resume": "<n>"}`:
  - `generate` — dispatch, `"agent": "branch-reviewer"`, `"heartbeat": "[B · review-plan · iter {meta}] → branch-reviewer"`, `"promptSource": "instructions/plan_orchestration_instructions_core.md → ## Phase B — End-of-branch general review → ### B.1 Generate the review plan"`. Outcomes: `returned` → `meta`; `questions` → `commit_questions`; `blocker` → `<esc>` `blocker`; `error` → `<esc>` `error`.
  - `answer` — dispatch, `branch-reviewer`, `"heartbeat": "[B · review-plan · answers] → branch-reviewer"`, no `promptSource`, the same four outcomes as `generate`.
  - `revise` — dispatch, `branch-reviewer`, `"heartbeat": "[B · review-plan · iter {meta}] → branch-reviewer"`, no `promptSource`, the same four outcomes.
  - `meta` — dispatch, `"agent": "review-plan-reviewer"`, `"heartbeat": "[B · meta-review · iter {meta}] → review-plan-reviewer"`, `"promptSource": "instructions/plan_orchestration_instructions_core.md → ## Phase B — End-of-branch general review → ### B.2 Meta-review the review plan"`. Outcomes: `PASS` → `commit_review`; `FAIL` → `{"to": "revise", "increment": "meta", "onCap": {"binding": "<escalate>", "reason": "cap", "summary": "the review plan did not pass its meta-review in {cap} iterations"}}`; `blocker` and `error` → `<esc>`.
  - `commit_questions` — function `commit_questions`: `committed` → `questions_push`; `landed_wrong` and `error` → `<ask:commit_questions>`.
  - `questions_push` — function `push_branch`: `pushed` → `{"binding": "<review_ask>", "resume": "answer"}`; `push_held` → `<ask:questions_push>`; `branch_gone` → `<esc>` `branch_gone`; `error` → `<ask:questions_push>`.
  - `commit_review` — function `commit_review`: `committed` → `meta_flip`; `landed_wrong` and `error` → `<ask:commit_review>`.
  - `meta_flip` — function `flip_meta_entry`: `committed` → `review_push`; `landed_wrong` and `error` → `<ask:meta_flip>`.
  - `review_push` — function `push_branch`: `pushed` → `pick`; `push_held` → `<ask:review_push>`; `branch_gone` → `<esc>` `branch_gone`; `error` → `<ask:review_push>`.
- [ ] Keep every other key, node, outcome, counter, binding and key order exactly as `task_architecture_review.graph.json` has them, from `pick` to `loop_end`: `pick`'s `done` goes to `close`, `implement`'s `already_passing` goes to `<escalate>` reason `already_passing`, and there is no `review` node. Serialise with two-space indentation and a trailing newline, as that file is.
- [ ] `outerLoopScripts.ts`: add `Object.freeze({ file: 'task_branch_review.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false })` after the `task_architecture_review.graph.json` row. Give it a one-line comment in the shape of that row's: the branch review graph the watcher's `--flows` directory carries for `devscene-run-driver`, which no session walks. Read `cli/src/core/writer.ts`'s re-run-contract table and this module's header. Add a second entry somewhere only where the `task_architecture_review.graph.json` row has one.
- [ ] `cli/test/outer-loop-scripts.test.mjs`: add `['flows/task_branch_review.graph.json', 0o644]` after the `task_architecture_review` row, so the suite asserts the file ships verbatim with its mode.

**Verification:**

- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/task_branch_review.graph.json` exits 0.
- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes, the new row included.
- Every function node routes `error` to `<ask>` resuming at itself, and `landed_wrong` and `push_held` likewise. The only edge into `<review_ask>` is `questions_push`'s `pushed`, and it resumes at `answer`.
  - **Deviations from plan:** Per the answered escalation `harness-runs/clarifications/feat_branch_review_driver/answer_1.md`, there is no `meta` counter: the meta-review loop uses the existing `iteration` counter (cap 5), so `counters` is unchanged from `task_architecture_review.graph.json`; `meta`'s `FAIL` carries `"increment": "iteration"`; the heartbeats are `[B · review-plan · iter {iteration}] → branch-reviewer` (`generate`, `revise`), `[B · review-plan · answers · iter {iteration}] → branch-reviewer` (`answer`) and `[B · meta-review · iter {iteration}] → review-plan-reviewer` (`meta`). `flow-graph.schema.json` is unchanged.

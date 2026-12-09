### Task 1 — Ship the `task_skeptic_review` graph and its `OUTER_LOOP_SCRIPTS` row

**Goal:** Add the graph the run driver will walk for Phase C2 — `cli/templates/scripts/flows/task_skeptic_review.graph.json`, flow `task_skeptic_review` — and ship it into an adopter's `<scriptsDir>/flows/` beside the other six graphs.

**What the graph is, and the rules it carries.**
- Phase C2 is one graph, never two rows: the skeptic review, its meta-review and the fix loop over row `C2.4`.
- `skeptic-reviewer` reviews the fixed branch at `generate`. It returns `PASS` (no file) or `FAIL` (the skeptic-review index written), either optionally carrying `questions`.
- The meta-review runs only on `FAIL`. A question-free `PASS` goes past the meta-review and the fix loop: `pass_flip` ticks `C2g`, `meta_flip` ticks `C2m`, then `pick` finds no index and `close` ticks `C2f`.
- A `FAIL` goes to `meta`, where `review-plan-reviewer` meta-reviews the index; a meta `FAIL` re-dispatches the skeptic at `revise` under the `iteration` counter's cap of 5. A meta `PASS` commits the index with the `C2g` tick at `commit_review`, then `meta_flip` ticks `C2m` alone, then the per-entry loop walks row `C2.4` with no per-unit review.
- Questions on an index-writing return (`FAIL` at `generate` or `answer`, any return at `revise`) are the outcome `questions`: `commit_questions` commits the index with no tick, `questions_push` pushes it, then the run parks through `<review_ask>` resuming at `answer`. Questions on a `PASS` at `generate` or `answer` are the outcome `pass_questions`, which parks straight through `<review_ask>` resuming at `answer`: there is no index to commit or push.
- The answer re-dispatch at `answer` is read as `generate`'s return, so it carries `generate`'s outcomes.
- Every function node routes `error` and `landed_wrong` to `<ask>` resuming at itself, as `harness-runs/lessons.md` → *"A failed deterministic step … parks so that answering it re-runs that step alone"* requires.

**The generator inputs this file must equal.** Task 7 holds this file, `flow` and `description` aside, byte-equal to `devscene-flow-host/tests/entry_loop_graph.py` → `entry_loop_document(review=False, already_passing_closes=False, closes_row=True, generator=…, meta_review=…, meta_cap_summary=…, verdicts=True)`. Every field that differs from `task_branch_review.graph.json` comes from one input:
- `generator` = `("skeptic-reviewer", "[C2 · skeptic-review · iter {iteration}] → skeptic-reviewer", <generate's promptSource below>)` — `agent` and heartbeats of `generate`, `answer` and `revise` (the generator derives `answer`'s by inserting ` · answers` before ` · iter`), and `generate`'s `promptSource`;
- `meta_review` = `("review-plan-reviewer", "[C2 · meta-review · iter {iteration}] → review-plan-reviewer", <meta's promptSource below>)` — `meta`'s `agent`, `heartbeat` and `promptSource`;
- `meta_cap_summary` = `"the skeptic review did not pass its meta-review in {cap} iterations"` — `meta`'s `FAIL` `onCap` `summary`, the one `meta` field the `meta_review=` variant does not already set this way (its default is `task_branch_review`'s `"the review plan did not pass its meta-review in {cap} iterations"`);
- `verdicts=True` — the outcome list, the function list, the `PASS` / `pass_questions` edges and the `pass_flip` node.

**Where this task stops.** It writes data and one shipped-table row. Nothing loads the graph until Task 14 adds its row to `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES`. These belong to other tasks; do not edit their files:
- the outcome constant `PASS_QUESTIONS_OUTCOME` and the executor that returns it: Task 6 (`host/entry_loop.py`, `host/loop_prompts.py`);
- the test holding this file to the canonical generator: Task 7;
- the core sections the two `promptSource` values cut, which Task 2 leaves at one fenced block each;
- core agreement over the graph: Task 9;
- adding the file to `package.json` → `validate:graphscene-schema`: Task 16.

### Targets

- `cli/templates/scripts/flows/task_skeptic_review.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts` → `OUTER_LOOP_SCRIPTS`
- `cli/test/outer-loop-scripts.test.mjs` — the shipped-file list naming the `flows/` rows with mode `0o644`

**Work:**

- [ ] Write the graph as `cli/templates/scripts/flows/task_branch_review.graph.json` is today — read it — with exactly these top-level differences:
  - `"flow": "task_skeptic_review"`. The `description` is: `Phase C2: one skeptic-reviewer dispatch over the fixed branch. A question-free PASS writes no file and ticks C2g, C2m, then C2f. A FAIL has review-plan-reviewer meta-review the skeptic-review index, a meta FAIL re-dispatching the reviewer under a 5-iteration cap. Questions on a FAIL commit the index with no tick and push it; questions on a PASS commit nothing; either parks until answered, and the answer re-dispatch is read as the first dispatch. A meta PASS commits the index and the meta-review findings with the C2g tick, ticks C2m, then walks the per-entry loop over the skeptic-review index's first [ ] finding with no per-unit review — one implementer dispatch per unit, one unit commit and a push — and, once no finding is open, the C2f ledger flip and its push.`
  - `vocabulary.outcomes`: drop `"returned"`; after `"FAIL"` the last two are `"questions": {}` then `"pass_questions": {}`. Bindings, `start`, `entries` (`generate`, `answer`, `meta_flip`, `pick`), `counters`, `paths` and `reports` are unchanged.
  - `vocabulary.functions`: `pick_entry`, `advance_layer`, `commit_entry`, `push_branch`, `flip_row_entry`, `commit_review`, `flip_review_entry`, `commit_questions`, `flip_meta_entry`.
- [ ] Replace the generator nodes with these ten, in this order, ahead of `pick`. `<esc:r>` is `{"binding": "<escalate>", "reason": "<r>"}`, `<ask:n>` is `{"binding": "<ask>", "resume": "<n>"}` and `<park>` is `{"binding": "<review_ask>", "resume": "answer"}`:
  - `generate` — dispatch, `"agent": "skeptic-reviewer"`, `"heartbeat": "[C2 · skeptic-review · iter {iteration}] → skeptic-reviewer"`, `"promptSource": "instructions/plan_orchestration_instructions_core.md → ## Phase C2 — Adversarial skeptic review of the implemented branch → ### C2.1 Generate the skeptic review"`. Outcomes, in order: `PASS` → `pass_flip`; `FAIL` → `meta`; `questions` → `commit_questions`; `pass_questions` → `<park>`; `blocker` → `<esc:blocker>`; `error` → `<esc:error>`.
  - `answer` — dispatch, `skeptic-reviewer`, `"heartbeat": "[C2 · skeptic-review · answers · iter {iteration}] → skeptic-reviewer"`, no `promptSource`, the same six outcomes as `generate`.
  - `revise` — dispatch, `skeptic-reviewer`, `generate`'s heartbeat, no `promptSource`. Outcomes: `PASS` → `meta`; `FAIL` → `meta`; `questions` → `commit_questions`; `blocker` and `error` → `<esc:…>`. No `pass_questions`: the index exists at `revise`.
  - `meta` — dispatch, `"agent": "review-plan-reviewer"`, `"heartbeat": "[C2 · meta-review · iter {iteration}] → review-plan-reviewer"`, `"promptSource": "instructions/plan_orchestration_instructions_core.md → ## Phase C2 — Adversarial skeptic review of the implemented branch → ### C2.2 Meta-review the skeptic review"`. Outcomes: `PASS` → `{"to": "commit_review", "reset": "iteration"}`; `FAIL` → `{"to": "revise", "increment": "iteration", "onCap": {"binding": "<escalate>", "reason": "cap", "summary": "the skeptic review did not pass its meta-review in {cap} iterations"}}`; `blocker` and `error` → `<esc:…>`.
  - `commit_questions`, `questions_push`, `commit_review` — exactly as `task_branch_review.graph.json` has them.
  - `pass_flip` — function `flip_review_entry`: `committed` → `meta_flip`; `landed_wrong` and `error` → `<ask:pass_flip>`.
  - `meta_flip`, `review_push` — exactly as `task_branch_review.graph.json` has them.
- [ ] Keep every node from `pick` to `loop_end` exactly as `task_branch_review.graph.json` has them. Serialise with two-space indentation and a trailing newline, as that file is.
- [ ] `outerLoopScripts.ts`: add `Object.freeze({ file: 'task_skeptic_review.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false })` after the `task_branch_review.graph.json` row, with a one-line comment in the shape of that row's: the skeptic review graph the watcher's `--flows` directory carries for `devscene-run-driver`, which no session walks. Read `cli/src/core/writer.ts`'s re-run-contract table and this module's header, and add a second entry somewhere only where the `task_branch_review.graph.json` row has one.
- [ ] `cli/test/outer-loop-scripts.test.mjs`: add `['flows/task_skeptic_review.graph.json', 0o644]` after the `task_branch_review` row.

**Verification:**

- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/task_skeptic_review.graph.json` exits 0.
- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes, the new row included.
- Every function node routes `error` to `<ask>` resuming at itself, `landed_wrong` and `push_held` likewise. The edges into `<review_ask>` are `questions_push`'s `pushed` and the `pass_questions` of `generate` and `answer`, each resuming at `answer`.

**Deviations from plan:**
- The `node schemas/validate.mjs validate … -d cli/templates/scripts/flows/task_skeptic_review.graph.json` bullet was not run by the unit. It is a gate command: `commands.test` → `scripts/run-gates.sh` → gate `3g` runs `npm run validate:graphscene-schema`. It is deferred to the Run gates phase, which covers this file once Task 16 adds it to that script's `-d` list.
- The node-routing bullet was checked by reading the written graph, not by running a command. Each of the ten function nodes routes `error` to `<ask>` resuming at itself. Every `landed_wrong` and `push_held` edge does the same. The only `<review_ask>` edges are `questions_push.pushed`, `generate.pass_questions` and `answer.pass_questions`, each resuming at `answer`.
- The graph was written by hand with the file tools. A Node script that would have derived it from `task_branch_review.graph.json` and round-tripped its serialisation was refused under this session's don't-ask permission mode. Byte equality with the canonical generator is Task 7's test.

### Task 1 — Ship the `task_parity_review` and `task_architecture_review` graphs and their `OUTER_LOOP_SCRIPTS` rows

**Goal:** Add the two graphs the run driver will walk for Phase A1.5 and Phase A2 — `cli/templates/scripts/flows/task_parity_review.graph.json` (flow `task_parity_review`) and `cli/templates/scripts/flows/task_architecture_review.graph.json` (flow `task_architecture_review`) — and ship both into an adopter's `<scriptsDir>/flows/` beside the planning, setup and implementation graphs.

**Where this task stops.** It writes data and two shipped-table rows. Nothing loads either graph until Task 15 adds the rows to `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES`. The functions `commit_review` and `flip_review_entry` it names are Task 7's (`host/entry_loop.py`); the test holding these files byte-for-byte to the canonical generator is Task 11's; core agreement over them is Task 13's; adding them to `package.json` → `validate:graphscene-schema` is Task 17's. The `promptSource` headings it names are made one-block by Task 3. Do not edit any of those files.

### Targets

- `cli/templates/scripts/flows/task_parity_review.graph.json` (new)
- `cli/templates/scripts/flows/task_architecture_review.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts` → `OUTER_LOOP_SCRIPTS`
- `cli/test/outer-loop-scripts.test.mjs` — the shipped-file list naming the three existing `flows/` rows with mode `0o644`

**Work:**

- [ ] Write each graph as `cli/templates/scripts/flows/task_implementation.graph.json` is today — read it; it is `devscene-flow-host/tests/entry_loop_graph.py` → `entry_loop_document(review=False, already_passing_closes=False, closes_row=True)` with its own `flow` and `description` — with exactly these differences, the same in both files except where the table below differs:
  - `vocabulary.outcomes` gains `"PASS": {"verdict": "pass"}` then `"FAIL": {"verdict": "fail"}`, appended after `"blocker"`.
  - `vocabulary.functions` gains `"commit_review": {}` then `"flip_review_entry": {}`, after `"flip_row_entry"`.
  - `"start": "generate"` and `"entries": ["generate", "pick"]`.
  - Four nodes come first in `nodes`, before `pick`, in this order: `generate` `{"kind": "dispatch", "agent": <agent>, "heartbeat": <heartbeat>, "promptSource": <promptSource>, "outcomes": {"PASS": {"to": "pass_flip"}, "FAIL": {"to": "commit_review"}, "blocker": {"binding": "<escalate>", "reason": "blocker"}, "error": {"binding": "<escalate>", "reason": "error"}}}`; `commit_review` `{"kind": "function", "function": "commit_review", "outcomes": {"committed": {"to": "review_push"}, "landed_wrong": {"binding": "<ask>", "resume": "commit_review"}, "error": {"binding": "<ask>", "resume": "commit_review"}}}`; `review_push` `{"kind": "function", "function": "push_branch", "outcomes": {"pushed": {"to": "pick"}, "push_held": {"binding": "<ask>", "resume": "review_push"}, "branch_gone": {"binding": "<escalate>", "reason": "branch_gone"}, "error": {"binding": "<ask>", "resume": "review_push"}}}`; `pass_flip` `{"kind": "function", "function": "flip_review_entry", "outcomes": {"committed": {"to": "close"}, "landed_wrong": {"binding": "<ask>", "resume": "pass_flip"}, "error": {"binding": "<ask>", "resume": "pass_flip"}}}`.
- [ ] The per-file values:

  | | `task_parity_review` | `task_architecture_review` |
  |---|---|---|
  | `<agent>` | `business-parity-reviewer` | `architecture-reviewer` |
  | `<heartbeat>` | `[A1.5 · parity-review · iter {iteration}] → business-parity-reviewer` | `[A2 · arch-review · iter {iteration}] → architecture-reviewer` |
  | `<promptSource>` | `instructions/plan_orchestration_instructions_core.md → ## Phase A1.5 — Business-parity review of the implemented branch → ### A1.5.1 Generate the parity review` | `instructions/plan_orchestration_instructions_core.md → ## Phase A2 — Architecture review of the implemented branch → ### A2.1 Generate the architecture review` |
  | `description` | `Phase A1.5: one business-parity-reviewer dispatch over the implemented branch. A clean PASS writes no file and ticks A1.5g, then A1.5f; a FAIL commits the parity-review index with the A1.5g tick, then walks the per-entry loop over its first [ ] finding with no per-unit review — one implementer dispatch per unit, one unit commit and a push — and, once no finding is open, the A1.5f ledger flip and its push.` | the same sentence with `Phase A2`, `architecture-reviewer`, `the architecture-review index`, `A2g` and `A2f` in place of `Phase A1.5`, `business-parity-reviewer`, `the parity-review index`, `A1.5g` and `A1.5f` |

- [ ] Keep every other key, node, outcome, counter (`layer` cap 20, `iteration` cap 5, `redo` cap 2), binding and key order exactly as `task_implementation.graph.json` has them — `pick`'s `done` to `close`, `implement`'s `already_passing` to `<escalate>` reason `already_passing`, no `review` node. Serialise with two-space indentation and a trailing newline, as `task_implementation.graph.json` is.
- [ ] `outerLoopScripts.ts`: add `Object.freeze({ file: 'task_parity_review.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false })` and the same for `task_architecture_review.graph.json`, after the `task_implementation.graph.json` row, each with a one-line comment in the shape of that row's — the review graph the watcher's `--flows` directory carries for `devscene-run-driver`; no session walks it. Add nothing elsewhere unless the `task_implementation.graph.json` row carries a second entry somewhere (read `cli/src/core/writer.ts`'s re-run-contract table and this module's header); then add the same for each new file.
- [ ] `cli/test/outer-loop-scripts.test.mjs`: add `['flows/task_parity_review.graph.json', 0o644]` and `['flows/task_architecture_review.graph.json', 0o644]` beside the existing `flows/` rows, so the suite asserts each ships verbatim with its mode.

**Verification:**

- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/task_parity_review.graph.json -d cli/templates/scripts/flows/task_architecture_review.graph.json` exits 0.
- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes, the two new rows included.
- Every function node in both files routes `error` to `<ask>` resuming at itself, and `landed_wrong` / `push_held` likewise — the parks `harness-runs/lessons.md` → *"A failed deterministic step … parks so that answering it re-runs that step alone"* requires.

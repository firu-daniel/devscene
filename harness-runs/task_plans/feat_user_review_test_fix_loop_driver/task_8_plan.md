### Task 8 — Give the round's Run gates graph the reviewed fix loop

**Goal:** Make the graph the run driver walks for a user-review round's Run gates enter a reviewed fix loop on G.0's `fix` arm, instead of ending at `gates_end`. The loop gives each test fix one implementer dispatch and one review per layer, sends a failed review back to the implementer, checks the layer's review limit, closes a fix found already passing without a review, commits and pushes each fix, and returns to `resolve` once no fix is open.

**Depends on:** Tasks 1–7 are the pieces the walk needs. None of them reads this file.

**Where this layer stops.** This task changes the graph's JSON alone. Once it lands, the round's walk reaches `pick` on the `fix` arm, so until Task 9 wires the loop in, a fix-arm drive fails at `pick`. Until Tasks 11–13 update their suites, the round's agreement check 22 and the round's drive suites fail. This repository's own copy under `scripts/flows/` is Task 17's. The task run's graph `task_run_gates.graph.json` is unchanged.

### Targets

- `cli/templates/scripts/flows/user_review_run_gates.graph.json`

**Work:**

- [ ] Routing: `resolve`'s `fix` goes to `pick`. `gates`'s `in_session` keeps `{"to": "gates_end"}`. Every other existing node and edge is unchanged.
- [ ] New nodes, in this order after `plan_push`, copied from `cli/templates/scripts/flows/user_review_fixes.graph.json` with two differences:
  - The nodes are `pick`, `limit`, `implement`, `review`, `advance`, `commit` and `fix_push`, the last being that graph's `push` renamed, with `commit`'s `committed` going to `fix_push` and `fix_push`'s `push_held` and `error` resuming at `fix_push`.
  - `pick`'s `done` is `{"to": "resolve"}`.
  - `implement`'s `already_passing` is `{"to": "advance", "reset": "iteration"}`, as in `task_run_gates.graph.json`, never an escalation.
  - Every other edge is byte-for-byte that graph's: `pick` `next` → `limit` with `reset: layer`; `limit` `within` → `implement`, `spent` → `<escalate>` `cap` with summary `the layer's review limit is spent`; `implement` `implemented` → `review`; `review` `PASS` → `advance` with `reset: iteration`, `FAIL` → `limit` with `increment: iteration` and its `onCap`; `advance` `more_layers` → `limit`; `commit` with `atomicWithPredecessor: true`, `no_work` → `pick` with `increment: redo`; `fix_push` `pushed` → `pick` with `reset: redo`; every `error` and `push_held` → `<ask>` resuming at the node.
- [ ] Vocabulary:
  - Outcomes gain `next`, `done`, `implemented`, `prohibited`, `already_passing`, `park_point_landed`, `more_layers`, `last_layer`, `no_work`, `within` and `spent`.
  - `<escalate>`'s reasons gain `no_work`.
  - Functions gain `pick_entry`, `advance_layer`, `commit_entry` and `check_review_limit`.
  - Counters gain `layer` (cap 20) and `redo` (cap 2) beside `iteration` (cap 5).
- [ ] `description`: rewrite it to say the walk runs the round's Run gates and its test fixes. On G.0's `fix` arm it runs the reviewed unit loop over the plan's first open finding — per layer one implementer dispatch and one `layer-reviewer` review, a failed review going back to the implementer through the review limit, a finding whose test already passes closed by its commit — then one commit and one push per finding, and returns to `resolve` when no finding is open. The walk ends at `gates_end` only on a launcher answer of `in-session`, so the engine session runs the round's Run gates. Keep the sentences on the gates, the plan, the round cap, the interrupted wait and the run driver as its only reader.

**Verification:**

- `jq -r '.nodes.resolve.outcomes.fix.to, .nodes.pick.outcomes.done.to, .nodes.implement.outcomes.already_passing.to, .nodes.gates.outcomes.in_session.to' cli/templates/scripts/flows/user_review_run_gates.graph.json` prints `pick`, `resolve`, `advance`, `gates_end`.
- `jq -S '.nodes.review, .nodes.limit' cli/templates/scripts/flows/user_review_run_gates.graph.json` equals `jq -S '.nodes.review, .nodes.limit' cli/templates/scripts/flows/user_review_fixes.graph.json`.
- `jq -S '.nodes.write, .nodes.revise, .nodes.arch' cli/templates/scripts/flows/user_review_run_gates.graph.json` equals the same query over `task_run_gates.graph.json`.

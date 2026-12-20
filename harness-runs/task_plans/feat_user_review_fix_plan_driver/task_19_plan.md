### Task 19 — Let a review loop's writer reach its round through function nodes

**Goal:** Widen GraphScene's check 9, `round-fan-out`, so that a graph may run calls, such as commits, between a review loop's writer and its round, while still refusing every other way into the round.

**Background.** Check 9 today requires a review loop's writer to route an outcome directly to the round, and admits an edge into the round only from its gates and its writer. The graph Task 2 adds commits and pushes the writer's plan before the review: `fix_plan_writer` → `commit_lessons` → `commit_draft` → `push_draft` → `fix_plan_round`. `load_graph` refuses that shape with two `round-fan-out` violations.

**Where this task stops.** It changes the check only. The walk needs no change: a function node is already run between any two nodes. The graph that uses the new shape is Task 2's.

### Targets

- `graphscene/src/graphscene/engine/static_check.py`
- `graphscene/tests/engine/test_static_check.py`
- `graphscene/README.md`

**Work:**

- [ ] `static_check.py`: compute, for a review loop, its **writer chain**: the function nodes reached from the writer by route edges that pass only through function nodes, less every node that has a predecessor over W other than itself, the writer or another node of the chain. Removing a node can disqualify the next, so repeat until nothing is removed. A resume at the node itself never disqualifies it. Look every id up with `.get`, so the check stays total.
- [ ] Use the chain in both review-loop clauses. The writer clause passes when the writer, or a node of its chain, has a route edge to the round. The other-edges clause also admits a route edge from a node of the chain; a binding edge resuming at the round stays refused, from a chain node too. Keep both reason texts and the report order as they are. A plain round is unaffected, and a writer that is not a dispatch node stays check 8's alone.
- [ ] State the rule in the module docstring, in generic words: the package names nothing of the harness, its graphs included.
- [ ] `graphscene/README.md` → `## What it is`, the `src/graphscene/engine/` row: where it describes `round-fan-out`'s review-loop rules, say that the writer reaches the round directly or through function nodes that only the writer leads to.
- [ ] Tests, planted over `_base` with `_function` nodes, each asserting the exact list returned, and the module docstring's account of the planted cases extended:
  - clean: one function node between writer and round; three in a row; one whose `crashed` outcome binds `<pause>` and resumes at itself;
  - a chain that never reaches the round: the writer clause fires;
  - a dispatch node between the writer and the round: both clauses fire;
  - a function node that routes to the round and is also reached from a node outside the chain: both clauses fire when it is the writer's only way in, and the other-edges clause alone when the writer also routes directly;
  - a chain of two whose first node is also reached from outside: the second is refused too;
  - a chain node resuming at the round through a binding: the other-edges clause fires.

**Verification:**

- `bash scripts/python-service.sh --package graphscene test tests/engine/test_static_check.py` passes, every existing case unedited.
- `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/task_plan_writing.graph.json` prints `{"stage": null, "violations": []}`.

**Deviations from plan:**

- Evidence downgrade: the second **Verification** bullet was not executed. The run's permission mode refused the `uv run … graphscene check …` command ("Permission to use Bash has been denied because Claude Code is running in don't ask mode"). The claim that the planning graph still loads rests on reading the change: the chain only adds admitted edges and ways to satisfy the writer clause, so a graph that passed check 9 before still passes it.
- **Assumption:** the chain is computed behind a writer that is not a dispatch node too, so such a graph gets check 8's violation alone; one test beyond the listed cases covers it. Reversible: it is one lookup in `_writer_chain`.
- Not changed: check 9's skip clause reads dispatch nodes' skips only, so a function node's skip into a review loop's round is still not refused, as before this task. The Work bullets name route and binding edges only.

### Task 8 — Add GraphScene static check 13 `atomic-one-predecessor`

**Goal:** Add the static check #508 left owed. A node flagged `atomicWithPredecessor` has exactly one predecessor other than itself, and that predecessor is not flagged. Held nodes therefore cannot chain, and a PAUSE is deferred by at most one node. The check is generic: it names no DevScene node, outcome or meaning.

**Depends on:** Task 4. The shipped planning graph is reshaped there so that each flagged node (`commit_round_pass`, `commit_round_fail`, `flip_p2_no_ui`, `commit_ui_test_plan`) has one unflagged predecessor, and this check must load it. Wiring the new fixture into the root `package.json` → `validate:graphscene-schema` is **Task 15's**, because the root manifest is the catch-all layer's. This task changes no schema key and keeps `formatVersion` 6.

### Targets

- `graphscene/src/graphscene/engine/static_check.py`
- `graphscene/tests/fixtures/flow_graph/static_negative_atomic_one_predecessor.json` (new): a copy of `valid_generic.json` with one change.
- `graphscene/tests/engine/test_static_check.py`: its `_NEGATIVES` entry and the planted clause cases.
- `graphscene/tests/facade/test_loading.py`: its `_STATIC_NEGATIVES` entry.
- `graphscene/README.md`: the `src/graphscene/engine/` row and **STOP and PAUSE.**
- Any `graphscene/tests/fixtures/flow_graph/valid_*.json` that check 13 would reject, plus the hand-written expectations that read it. Change one **only** if the check rejects it.

**Work:**

- [ ] `static_check.py`: add check 13 `atomic-one-predecessor`, run after check 9, so `static_violations` returns checks 1, 2, 3, 8, 9 and 13 in that order. Update the module docstring's rule.
  - A predecessor of node `n` is every node other than `n` whose walked edge set W, as `_walked` already defines it, contains `n`: a route edge's `to`, a binding edge's `resume`, a dispatch or function node's skip `to`, and a round's fan-out to its gates.
  - A self-edge (an `<ask>` resuming at the node itself) is not a predecessor.
  - For every `DispatchNode` or `FunctionNode` with `atomic_with_predecessor`, in node-key order:
    - zero or two or more predecessors is `atomic-one-predecessor: node '<id>' is flagged atomicWithPredecessor and has <k> predecessors, not 1`;
    - one flagged predecessor is `atomic-one-predecessor: node '<id>' is flagged atomicWithPredecessor and so is its predecessor '<p>'`.
  - The violation path is `nodes.<id>.atomicWithPredecessor`. The check is total: targets are looked up with `.get`.
- [ ] `static_negative_atomic_one_predecessor.json`: `valid_generic.json` with one change, `"atomicWithPredecessor": true` on a node that two edges reach. Its one expected `Violation` is hand-written from reading the fixture.
- [ ] `test_static_check.py`:
  - the fixture's `_NEGATIVES` entry;
  - planted graphs built through `build_flow_graph`, one per clause: no predecessor, two predecessors, a flagged predecessor;
  - one clean case, a flagged node whose only other edge is a self-resume;
  - each asserting the exact reason text.

  `test_loading.py`: the `_STATIC_NEGATIVES` entry with the violation's path.
- [ ] Load every committed `valid_*.json` fixture through `load_graph_file`. Where one (`valid_function.json` carries a flagged node) is rejected by check 13, give it the smallest change that keeps it a flagged example with one unflagged predecessor, and move every hand-written expectation that reads the changed part in the same edit.
- [ ] `graphscene/README.md`: name check 13 in the `src/graphscene/engine/` row's list of static checks. In **STOP and PAUSE.**, add one sentence: a flagged node has exactly one unflagged predecessor (check 13), so PAUSE waits at most one node.

**Verification:**

- `bash scripts/python-service.sh --package graphscene test tests/engine/test_static_check.py` and `bash scripts/python-service.sh --package graphscene test tests/facade/test_loading.py` pass. When a `valid_*.json` fixture changed, the suite file holding its expectations is run the same way, being a file this task edited.
- `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/task_plan_writing.graph.json` still prints `{"stage": null, "violations": []}`, because Task 4's graph satisfies check 13.
- `grep -niE 'commit|ledger|devscene|push' graphscene/src/graphscene/engine/static_check.py` finds no DevScene vocabulary in the new check: GraphScene stays flow-neutral.

**Deviations from plan:**

- The plan asks for `valid_generic.json` with one change, the flag on a node two edges reach. No dispatch or function node of `valid_generic.json` has two predecessors under check 13's definition: `draft` has only `review_round` (its `rejected` edge), and `edit_check` has only `review_round` (its fan-out). Flagging either alone passes check 13, so the fixture takes two changes: `"atomicWithPredecessor": true` on `draft`, and `edit_check`'s held `crashed` outcome routed `{ "to": "draft" }` in place of its `<halt>` binding, giving `draft` two predecessors. Expected violation: `nodes.draft.atomicWithPredecessor`, `atomic-one-predecessor: node 'draft' is flagged atomicWithPredecessor and has 2 predecessors, not 1`. The `test_static_check.py` module docstring records the exception to the one-change rule.
- The verification bullet `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/task_plan_writing.graph.json` was refused by the tool layer (a don't-ask-mode denial). The claim instead rests on a probe run through `bash scripts/python-service.sh --package graphscene probe harness-runs/scratch/task8_check13.py <repo_root>`, which called `load_graph_file` on that graph and on every `graphscene/tests/fixtures/flow_graph/valid_*.json`, and printed `loaded` for all five (`task_plan_writing.graph.json`, `valid_function.json`, `valid_generic.json`, `valid_hooks.json`, `valid_plain_round.json`). The `graphscene check` command line itself was not run. No `valid_*.json` fixture changed.
- `.claude/context/graphscene.md` → `## Errors and the loading order` still says `static_violations` returns "checks 1, 2, 3, 8 and 9". That file is outside this layer's path; flagged for the catch-all layer.

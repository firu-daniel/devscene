### Task 11 — The canonical block gains a generator, and the two shipped graphs are held to it

**Goal:** `devscene-flow-host/tests/entry_loop_graph.py` → `entry_loop_document` gains the review-generating variant, so the loop's shape is still built in one place, and `tests/test_entry_loop_graph.py` holds `task_parity_review.graph.json` and `task_architecture_review.graph.json` to it byte-for-byte as it holds `task_implementation.graph.json` today.

**Depends on:**
- Task 1: the two shipped files under `cli/templates/scripts/flows/` — the `closes_row` block plus `PASS` / `FAIL` outcomes after `blocker`; functions `commit_review`, `flip_review_entry` after `flip_row_entry`; `start` `generate`, `entries` `["generate", "pick"]`; the nodes `generate`, `commit_review`, `review_push`, `pass_flip` first, then the block's nodes; each file's `agent`, `heartbeat`, `promptSource` and `description` as Task 1's table gives them. Read the shipped files; they are the shape this generator must emit.
- Task 7: `entry_loop.GENERATE_NODE == "generate"`, `COMMIT_REVIEW == "commit_review"`, `FLIP_REVIEW_ENTRY == "flip_review_entry"`.

**Where this task stops.** Core agreement over the graphs is Task 13's; the shipped files are not edited here — a difference is fixed in the generator, or reported if the shipped file contradicts Task 1's stated shape.

### Targets

- `devscene-flow-host/tests/entry_loop_graph.py`
- `devscene-flow-host/tests/test_entry_loop_graph.py`

**Work:**

- [ ] `entry_loop_document` gains keyword `generator: tuple[str, str, str] | None = None` — `(agent, heartbeat, promptSource)` — valid only with `closes_row=True` (a `ValueError` otherwise). With it the document gains exactly Task 1's additions, in Task 1's order and key order, the outcome and function names taken from their owners (`loop_prompts.FAIL_OUTCOME`, this module's `PASS_OUTCOME`, `entry_loop.GENERATE_NODE`, `COMMIT_REVIEW`, `FLIP_REVIEW_ENTRY`, `planning_functions` outcomes) and new node-id constants `COMMIT_REVIEW_NODE = "commit_review"`, `REVIEW_PUSH_NODE = "review_push"`, `PASS_FLIP_NODE = "pass_flip"`. `entry_loop_graph` passes the keyword through.
- [ ] Update the module docstring's rule with the generator variant — `generate`'s four outcomes, the three function nodes and their parks, `start` and `entries` — in its existing style.
- [ ] `tests/test_entry_loop_graph.py`: for each of the two shipped files, load its JSON read-only and assert it equals `entry_loop_document(review=False, already_passing_closes=False, closes_row=True, generator=(<agent>, <heartbeat>, <promptSource>))` with its `flow` and `description` replaced by the file's — the agent, heartbeat and promptSource written as literals in the test, not read from the file; assert `entry_loop_graph(…)` loads; and a case that `generator` without `closes_row` raises. Update the test header to name the two graphs.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_entry_loop_graph.py` passes, the `task_implementation` case unchanged.

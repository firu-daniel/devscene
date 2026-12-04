### Task 11 — Remove `--skipped` from `devscene-flow-walker`

**Goal:** `devscene-flow-walker` no longer takes `--skipped` on any verb, and refuses it the way it refuses any flag a verb does not have. No run-mode skipped ids reach the walk from its command line.

**Depends on:**
- Task 1, which removed the graph's `run_mode_skips_*` predicates and dropped `--skipped` from `flow-walker.sh`'s usage header and the walker suites' helper.
- Task 2, which dropped it from every other `cli` caller.
- Task 4, which dropped it from the planning core's walker forms.

No caller passes the flag any more.

**Where this task stops.** `host/walking.py` → `open_walker` keeps its `skipped` keyword, and `host/predicates.py` keeps its run-mode pattern, until Task 13. This task only stops passing the keyword from the command layer. The README's flag table and **Differences** entries are Task 16's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/arguments.py`
- `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py`
- `devscene-flow-host/tests/test_arguments.py`
- `devscene-flow-host/tests/test_flow_walker.py`
- `devscene-flow-host/tests/test_flow_walker_concurrency.py`

**Work:**

- [ ] **`commands/arguments.py`.**
  - Remove `"--skipped"` from the `start` and `next` tuples in `FLAGS`.
  - Remove the `skipped` field from `Invocation` and its `values.get("--skipped")` line.
  - Add one sentence to the module docstring's rule: `--skipped`, which the retired bash walker took, is not a flag here, because the run mode it carried was removed. It is refused as any flag the verb lacks is.
- [ ] **`commands/flow_walker.py`.** Call `open_walker(repo_root, branch, graph)` without `skipped=`. Leave its docstring's "a run-mode drive" wording alone: that is GraphScene's execution mode.
- [ ] **`tests/test_arguments.py`.**
  - Drop `"--skipped", "none"` / `"--skipped", "D,E"` from the two parse cases that pass it, and `skipped=…` from their expected `Invocation`s.
  - The refusal-table row `(["current", *_WALK, "--skipped", "none"], "'--skipped' is not a flag of 'current'")` stays.
  - Add rows for `start` and `next` carrying `--skipped none`, refused with `'--skipped' is not a flag of 'start'` and `'--skipped' is not a flag of 'next'`. Those texts are the module's existing unknown-flag refusal applied to those verbs; read the exact form off that function rather than off a run.
- [ ] **`tests/test_flow_walker.py` and `tests/test_flow_walker_concurrency.py`.**
  - Delete `_NONE` and every `*_NONE` spread in both files.
  - In `test_flow_walker.py`, call `open_walker(root, _BRANCH, load_graph_file(_GRAPH))` without `skipped=`.
  - Delete `test_an_unresolved_run_mode_is_refused_with_the_hosts_reason`: the graph no longer asks a run-mode predicate, so that refusal is unreachable.
  - Update each file's module docstring wherever it names `--skipped` or the run-mode refusal.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_arguments.py` passes. This task edits that file.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_flow_walker.py` passes. This task edits that file.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_flow_walker_concurrency.py` passes. This task edits that file.
- `git grep -n -e '--skipped' -e 'skipped=' -- devscene-flow-host/src/devscene_flow_host/commands` prints only the new docstring sentence.

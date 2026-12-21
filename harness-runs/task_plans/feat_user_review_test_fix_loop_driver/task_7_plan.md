### Task 7 — Tell whether an earlier drive left a round's test fix unfinished

**Goal:** Answer, from `HEAD` and the open-fix record, whether an earlier drive started a test fix of the active round that has not landed. The next launch can then make it again whole, without parking on the edits and review files it left behind.

**Depends on:** Task 3: `host/fix_loop.py` → `review_gate_fix_row(number: int, j: int) -> LoopRow`, whose `park_label` is the text the open-fix record holds for a started test fix (Task 9 writes it on `pick`).

**Where this layer stops.** The answer is read; nothing is restored or written here. Task 10 calls it before the graph-change gate and hands the answer to the round's Run gates row. Task 6 restores on it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/open_review_gates.py`
- `devscene-flow-host/tests/test_open_review_gates.py`

**Work:**

- [ ] `unfinished_gate_fix(repo_root: Path, state_dir: str, branch: str, number: int) -> bool`, read from `HEAD`, never from the disk:
  - `False` unless `RG` is open in `read_committed_ledger_entries`.
  - Otherwise `j` is the highest-numbered test fix plan index of `review_gate_key(number)` that `HEAD` holds (`records/test_fix_plans.py` → `list_fix_plan_indices`, kept where `records/git_tracked.py` → `committed_files` or `is_tracked` holds it). None held is `False`.
  - Otherwise the answer is `host/fix_item_entry.py` → `unfinished_fix(repo_root, state_dir, branch, review_gate_fix_row(number, j))`. That function already reads the index in `HEAD`, the open-fix record, an uncommitted review file of the first open entry and an entry ticked on disk alone.
- [ ] Docstring: the rule above, and in *"Deliberately not covered"* that restoring and the working-tree check are the callers'. `unfinished_gate_paths` and its rule are unchanged.
- [ ] `test_open_review_gates.py`: cases, each with its expected answer written as a literal.
  - `RG` open and round 1's index committed with an open entry: the open-fix record naming `Finding 1 of gate round 1 of user-review round 1` is `True`; no record and no other evidence is `False`.
  - An untracked review file under `test_fix_point_reviews/<branch>_review_1_round_1/item_1/` is `True`.
  - That entry ticked on disk alone is `True`.
  - `RG` resolved in `HEAD` is `False`.
  - A record naming the task run's `Finding 1 of gate round 1` is `False`, and so is one naming round 2's fix while round 1 is active.
  - A task run's index on the same branch changes nothing.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_open_review_gates.py` passes.

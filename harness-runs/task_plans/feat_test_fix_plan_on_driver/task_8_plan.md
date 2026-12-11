### Task 8 — The Run gates function table: the `answer` arm, the round-cap hand-off, G.3's commit and the plan's route

**Goal:** Teach `RunGatesFunctions` the graph's new function nodes and outcomes:
- G.0's `answer` arm goes to the driver's answer mode;
- a `fail` at `MAX_GATE_ROUNDS` hands off;
- `commit_fix_plan` is G.3's commit;
- `route_fix_plan` reads the committed index into `fix`, `rerun` or `unfixable`;
- the pairs an answer-mode commit consumed are recorded.

**Depends on:**
- **Task 1**'s graph:
  - `resolve` (`resolve_gate_round`) routes `run`, `answer`, `hand_off`;
  - `gates` (`run_gate_round`) routes `passed`, `failed`, `capped`, `in_session`, `interrupted`;
  - `commit_plan` (`commit_fix_plan`) routes `committed`, `landed_wrong`;
  - `route` (`route_fix_plan`) routes `fix`, `rerun`, `unfixable`;
  - every function node routes `error`.
- **Task 4**: `records/test_fix_plans.py` → `test_fix_review_folder(state_dir, branch, gate_key, j) -> str`.
- **Task 5**: `host/gate_rounds.py` → `MAX_GATE_ROUNDS` (`5`), and `gate_answer_pairs(repo_root, state_dir, branch, gate_key, gate_round) -> tuple[GateAnswerPair, ...]`, each with `index`, `question` and `answer`.

**Where this layer stops.** Function nodes only: one effect each, checked before it acts, safe to run again (`.claude/context/devscene-flow-host.md` → `## Errors`). No walk, park or prompt here. Task 12 reads `consumed_answers` into the row's `consumed`, and Task 9 writes the `unfixable` park. The commit wrapper and push script stay the main checkout's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates.py`
- `devscene-flow-host/tests/test_run_gates.py`

**Work:**

- [ ] **Names and table.**
  - Add `COMMIT_FIX_PLAN = "commit_fix_plan"`, `ROUTE_FIX_PLAN = "route_fix_plan"`, `ANSWER_OUTCOME = "answer"`, `CAPPED_OUTCOME = "capped"`, `FIX_OUTCOME = "fix"`, `RERUN_OUTCOME = "rerun"` and `UNFIXABLE_OUTCOME = "unfixable"`.
  - `RUN_GATES_FUNCTIONS` gains `COMMIT_FIX_PLAN: COMMITTED_OUTCOME` and `ROUTE_FIX_PLAN: FIX_OUTCOME`, its step-mode outcomes. `RUN_GATES_EXEMPT` is unchanged.
- [ ] **`resolve` and `gates`.**
  - The `answer` arm narrates the reworded `ANSWER_LINE`, `G: round {j} is pending an answer; the driver writes its test fix plan in answer mode`, and is `Completed(ANSWER_OUTCOME)`. The `fix` arm keeps `FIX_LINE` and `hand_off`.
  - `run_gate_round` stays the only function that launches, still only on the `run` arm. A `fail` with `j >= MAX_GATE_ROUNDS` narrates `CAPPED_LINE`, `G: round {j} failed at the cap of {cap} gate runs; the engine session escalates from G.1`, and is `Completed(CAPPED_OUTCOME)`. A lower `fail` stays `failed`.
- [ ] **`commit_fix_plan`.**
  - **Where `{j}` comes from, here and in `route_fix_plan`:** `j` is the number of the highest-numbered index the function reads, never `resolve_gate_round`'s. Once G.3's commit lands an index with no open entry, `resolve_gate_round` counts it complete and returns `j + 1`, so a re-run after a landed commit, and every `route_fix_plan` line, would otherwise name the next round. The one `resolve_gate_round` read below is for its arm only.
  - The index is the highest-numbered entry of `records/test_fix_plans.py` → `list_fix_plan_indices(…, TASK_GATE_KEY)`. G.2 just wrote round `j`'s, and a re-run after a landed commit finds that same index. With none, the result is `Failed("agent", "commit_fix_plan at '<node>': no test fix plan index to commit")`.
  - Before committing, when `resolve_gate_round`'s arm is `answer`, keep `gate_answer_pairs(…)`.
  - Run `host/commit_points.py` → `commit_review_file(wrapper, repo_root, plan=<index rel>, flip=None, extra=test_fix_review_folder(…, j))`. That is G.3's `--unit review_plan_file --plan <test_fix_plan_path> --extra <test_fix_review_folder>`.
  - Map the result by `commit_outcome(landed_wrong_reason(result, flip=None))`, with exit 3 read as `committed`, as `host/entry_loop.py` → `EntryLoopFunctions` reads `commit_questions`'s.
  - A `committed` outcome narrates `G: round {j}'s test fix plan committed: <sha> <subject>`, `<sha>` being `not reported` when the call printed none. It then appends the kept pairs' `index` values to `consumed_answers`, a property returning them ascending and without duplicates for the instance's drive.
- [ ] **`route_fix_plan`.**
  - Take the highest-numbered index. It must be tracked and unmodified (`records/git_tracked.py` → `is_tracked`; `records/worktree_status.py` → `modified_tracked_paths` empty). Otherwise the result is `Failed("agent", "route_fix_plan at '<node>': <index> is not committed")`.
  - Then, on its text:
    - an open entry (`has_open_entry`) narrates `G: round {j}'s test fix plan has open entries; the engine session runs G.4` and is `fix`;
    - else a `Park answer consumed:` line (`has_park_answer_consumed`) narrates `G: round {j}'s answer called for no code change; the gates run again` and is `rerun`;
    - else it narrates `G: round {j}'s test fix plan has nothing the branch can fix` and is `unfixable`.
  - Extend the module docstring for all of this.
- [ ] **`tests/test_run_gates.py`**, extending the existing cases and the stubs the suite already plants:
  - the table binds exactly the graph's six functions (replacing the four-function case);
  - `answer` arm → `answer`;
  - round 5 `fail` → `capped`, round 4 `fail` → `failed`;
  - `commit_fix_plan`'s argv carries `--plan`, `--extra <review folder>` and no `--flip`;
  - its exit 3 → `committed`;
  - no index → the `Failed` reason;
  - an answer-mode commit records the pair indices in `consumed_answers`;
  - `route_fix_plan` gives `fix`, `rerun` and `unfixable` on three planted committed indices, and an uncommitted index gives its `Failed` reason.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates.py` passes. Every expected argv, outcome and line is a literal from this file and the core's G.3.
  - **Deviations from plan:**
    - **Assumption:** `route_fix_plan` with no index at all is `Failed("agent", "route_fix_plan at '<node>': no test fix plan index to route")`, mirroring `commit_fix_plan`'s no-index reason; the plan states no reason for that case. Reversible: one format string, `NO_INDEX_ERROR`.
    - **Assumption:** `commit_fix_plan` calls `gate_answer_pairs` on every run rather than branching on the arm itself; `gate_answer_pairs` already returns `()` off the `answer` arm, so the kept pairs are the plan's. Reversible: one call site.
    - Added two cases beyond the plan's list: a commit off the `answer` arm records no pair, and a tracked-but-modified index gives `route_fix_plan`'s `Failed` reason.

### Task 4 — Key the Run gates functions and prompts by gate key and ledger entry

**Goal:** Let the task run's Run gates functions, prompt builder and executor serve a user-review round too: the round's gate key picks its gate lanes and test fix plans, and its ledger entry is the one the pass ticks.

**Depends on:** Task 2, which adds `USER_REVIEW_RUN_GATES_ENTRY` (`"RG"`) to `records/ledger.py`, lets `host/commit_points.py` → `flip_ledger_entry` take it, and adds `records/test_fix_plans.py` → `review_gate_key(number)`.

**Where this task stops.** Every new keyword defaults to the task run's value, so `host/run_gates_run.py` and every task-run case behave and narrate exactly as before, and that module is not edited. The round's row runner, which passes the round's values, is Task 7's. The park texts are Task 5's.

**What the round needs from these classes.** The round's graph (Task 1) has no fix loop: its `resolve` ends the walk on the `fix` arm. So the round constructs `RunGatesFunctions` with `fix_loop=None`, and `_resolve`'s line on that arm must say that the engine session makes the fixes, not the driver.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates.py`
- `devscene-flow-host/src/devscene_flow_host/host/gates_dispatch.py`
- `devscene-flow-host/tests/test_run_gates.py`, `tests/test_gates_dispatch.py`

**Work:**

- [ ] `run_gates.py` → `RunGatesFunctions`: keywords `gate_key: str = TASK_GATE_KEY`, `entry: str = RUN_GATES_ENTRY` and `fix_line: str = FIX_LINE`. Every `resolve_gate_round`, `gate_label`, `test_fix_plan_path` and `test_fix_review_folder` call uses `gate_key`; `flip_run_gates` flips `entry`, commits `--artifact ledger-flip --entry <entry>` and narrates `TICKED_LINE` with it; the `fix` arm narrates `fix_line`. Add `SESSION_FIX_LINE: Final = "G: round {j}'s test fix plan has open findings; the engine session fixes them"`.
- [ ] `run_gates.py`: the module docstring says which values the three keywords take for each engine, and that the `G:` prefix of every line stays for a round, since the user-review core keeps the `G` phase tag (`plugin/instructions/user_review_fixes_instructions_core.md` → `## Phase G — Run gates`).
- [ ] `gates_dispatch.py` → `GatesPromptBuilder` and `GatesExecutor`: a keyword `gate_key: str = TASK_GATE_KEY`, used by every `resolve_gate_round`, `gate_log_path`, `test_fix_plan_path`, `test_fix_findings_dir` and `test_fix_review_folder` call. Update the docstring's *"Each of their calls reads `resolve_gate_round` for `TASK_GATE_KEY`"*.
- [ ] `test_run_gates.py`: with `gate_key` `review_2` and `entry` `RG`, `run_gate_round` launches label `review_2_round_1`, `commit_test_fix_plan` commits `test_fix_plans/<branch>_review_2_round_1.md` with its review folder, `flip_run_gates` flips `RG` and leaves `G` as it was, and `resolve` on the `fix` arm narrates `SESSION_FIX_LINE` when given it; a planted `task` index or lane beside them is neither read nor changed.
- [ ] `test_gates_dispatch.py`: with `gate_key` `review_2`, the `write`, `revise` and `arch` prompts name the round's log, earlier logs, index, findings folder and review folder, and a `task` index pending an answer gives the round's writer no pair.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates.py` passes, and so does `tests/test_gates_dispatch.py`, run the same way.
- Every task-run case in both suites passes unchanged.

**Deviations from plan:**
- `test_gates_dispatch.py` also gained `test_a_review_gate_keys_writer_is_checked_against_the_rounds_index`: `GatesExecutor` takes `gate_key` too, and no prompt case reaches its `_writer` index check.
- `run_gates.py`'s docstring no longer says the `fix` arm "sends the walk into the fix loop": with a user-review round's `fix_loop=None` graph, the arm ends the walk.

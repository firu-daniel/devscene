### Task 12 — Add core-agreement check 14 `function-park-resumes` and document the new functions

**Goal:** Hold the decided park shape as a check: every park this branch adds, at a commit node or a push node, resumes at its own node, as #508's failed calls do. Bring the flow host's README in line with the new function table, the push callable and the drive start.

**Depends on:** Task 11, which binds `push_branch` in `host/planning_functions.py` → `FUNCTIONS` and names the outcomes `landed_wrong` and `push_held`, and Task 4's graph, which routes each of those to `<ask>` resuming at the node itself. `CORE_FOR_FLOW`'s row, `task_plan_writing` → `plugin/instructions/task_plan_writing_instructions_core.md`, keeps its value. The reshaped graph is still the one flow it maps, so the row is re-verified here, not rewritten.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/README.md`

**Work:**

- [ ] `core_agreement.py`: add check 14 `function-park-resumes`, after check 12, and update the module docstring's list ("eight checks").
  - Every function node's outcome edge that is a `BindingEdge` to an `InterruptBinding` resumes at the node itself.
  - A violation is reported at `nodes.<id>.outcomes.<outcome>` with `function-park-resumes: node '<id>' parks '<outcome>' resuming at '<resume>', not at itself`.
  - Nodes come in key order and outcomes in declaration order.
  - Check 12 stays as written: it is the `error` edge's existence and shape.
- [ ] `test_core_agreement.py`:
  - a planted case per clause of check 14 (a function node's `push_held` parking with `resume` at another node), asserting the exact text;
  - a clean planted case;
  - the existing real-graph case, which still finds no violation over Task 4's graph with Task 11's table, checks 11, 12 and 14 included.
- [ ] `devscene-flow-host/README.md`, the `host` layer row: replace `commit_artifact, flip_ledger_entry and CommitPointError` with the module's names, `CommitResult`, `commit_artifact`, `landed_wrong_reason`, `flip_ledger_entry`, `CommitPointError` and `CommitRefLockError`. Add `push_branch`, `PushResult`, `push_script_path` and `PushPointError` (`host/push_points.py`), and `prepare_drive`, `DriveStart`, `restore_run_copy` and `RestoreError` (`host/drive_start.py`).
- [ ] `devscene-flow-host/README.md`, the `PlanningFunctions` section:
  - Rewrite its paragraph and function table for the five functions: what each commits, with `--flip`, without `--push`, and every result each returns and the edge it takes.
  - The `flip_ledger` row names only `flip_p2_no_ui`.
  - Describe the drive start's publish, restore and discard rule in one paragraph, citing `host/drive_start.py` rather than restating it, and name check 14 where checks 11 and 12 are named.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes.
- `grep -nE 'flip_p1|flip_p2\b|flip_p3|DONE_OUTCOME' devscene-flow-host/README.md` finds nothing.
- The README's `## The layers` table still names every public module the `host` layer exports, read against `ls devscene-flow-host/src/devscene_flow_host/host/`.

**Deviations from plan:**

- Check 14 skips the `FAILURE_OUTCOME` (`error`) edge: read literally ("every function node's outcome edge"), a misrouted `error` park would be reported by both check 12 and check 14, and the existing check-12 cases assert exactly one violation. The docstring and README state the `error` edge is check 12's alone; `test_a_failure_resuming_at_another_node_is_found_by_check_12_alone` pins it.
- `test_core_agreement.py` already failed 5 cases before this task (`KeyError: 'flip_p3'`: Task 4's graph removed `flip_p3`). Those cases were retargeted to `commit_task_plan` / `push_task_plan`; the function-bound case uses `push_task_plan`, since `commit_task_plan` is the only node binding `commit_task_plan` and re-pointing it adds a second, unbound-name violation.
- The `## The layers` `host` row lacked `host/call_failures.py` and `host/prompt_variants.py` before this task, so the third verification bullet could not hold with only the plan's names; both were added (`FAILURE_OUTCOME`, `function_failure_park`, `function_origin`, `answered_function_interrupt`; `declared_variant`, `dispatch_variant`, `findings_files`).
- The `## The planning functions` section's **Step mode** paragraph still said `done` for all four functions; rewritten to `committed` / `pushed` from `FUNCTIONS`, as it sits in the section the plan rewrites.

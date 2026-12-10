# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **Task 3 (`task_3_plan.md`): the `**Verification:**` grep cannot print nothing while `fake_launcher.py` keeps its delayed verdict writer**
   The third `**Verification:**` bullet requires `grep -nE 'killpg|getpgid|Popen|start_supervisor' devscene-flow-host/tests/test_gate_round.py devscene-flow-host/tests/fake_launcher.py` to print nothing. `devscene-flow-host/tests/fake_launcher.py` → `_play` starts its delayed verdict writer with `writer = subprocess.Popen(…, start_new_session=True)` on the `pending(line, after)` branch where `after > 0`. Task 3 does not remove that call, and it must not: `test_gate_round.py` → `test_pending_then_pass_returns_pass` and `test_pending_then_fail_returns_the_fail_line` both plant `fake_launcher.pending(…, after=2)`. Task 3's own fifth Work bullet expects `subprocess` to survive (*"Drop any import this leaves unused (`subprocess`, if nothing else uses it)"*). So the grep still prints the `_play` line after a correct implementation. The only way to make it print nothing deletes the writer, and that breaks tests the task does not edit.
   **Raised against:** "`grep -nE 'killpg|getpgid|Popen|start_supervisor' devscene-flow-host/tests/test_gate_round.py devscene-flow-host/tests/fake_launcher.py` prints nothing."
   **Must hold:** each `**Verification:**` check in `task_3_plan.md` must pass on a correct implementation of its own `**Work:**` bullets, and must not require removing code that other tests still need.
   **Class:** Wrong build
   **Failure:** If the Task 3 implementer runs the third Verification grep after doing the Work as written, then it prints `fake_launcher.py`'s `writer = subprocess.Popen(` line, so the task cannot be closed as verified. Deleting that writer to satisfy the grep instead makes `test_pending_then_pass_returns_pass` and `test_pending_then_fail_returns_the_fail_line` fail.
   **Fix:** In `task_3_plan.md` → `**Verification:**`, split the grep. Over `test_gate_round.py` keep `killpg|getpgid|Popen|subprocess|start_supervisor`. Over `fake_launcher.py` check only `start_supervisor|--supervise|setsid`. Then add `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gate_round.py`, already listed, as the evidence that the pending-after cases still pass. Do not ask for `Popen` to be removed from `fake_launcher.py`.

## Should Fix
1. **Story index (`chore_run_gates_round_end_best_effort_story_plan.md`) → `## Context` carries per-task and cross-task detail, and `Top risks:` is longer than 2–3 sentences.** The `task-plan-writer.md` step 7 (a) **story-level background only.** bullet asks for two things this Context does not do:
   - **Per-task detail and cross-task contracts belong in the per-task files.** The Context states one: *"The second flow-host task quotes the plugin's reworded Phase G sentences, so it ships after the plugin task"*. It also names one task's own symbols and literals: `test_the_supervisor_args_mirror_the_launcher`, the `--supervise` launch line and `--stop`, and the three `ROUND_*_LINE` literals.
   - **`Top risks:` should be 2–3 sentences.** It is six.

   The word count passes (457 of 500, by the bullet's own `awk` command), and every per-task file restates what it acts on, so no failure sentence can be completed and this is graded Should Fix. Trim the Context to background, and move the ship-order reason and the literals into `task_4_plan.md`, `task_1_plan.md` and `task_3_plan.md`, which already carry them.
2. **Story index → `## Scope register`: derivation entries A and B search only `'*.md'`, so the self-adopted `scripts/launch-sandboxed-gates.sh` header is in no row.** It carries the same *"The run driver ends one on STOP, the kill switch or a PAUSE during its wait"* sentence as the template. It is an adopter-facing template copy, which the `**Scope closure:**` bullet lists as an example of durable corpus text. Its only disposition is the `Manual setup required:` re-render line. Add a `no-change` row for it, reason "re-rendered by the owner after merge", so the disposition is on the register. Alternatively, widen entry A's pathspec to include `'scripts/*.sh' 'cli/templates/scripts/*.sh'`.

## Nice to Have
1. `task_3_plan.md` → `**Verification:**` fourth bullet: *"no change to `_end_round`'s control flow beyond the two `os.killpg` → `signal_group` substitutions"*. The Work also adds the `signal_group` parameter to `_end_round`'s signature and to `run_gate_round`'s call sites. Say so, so the diff check matches the Work.
2. `task_3_plan.md` → third Work bullet: the assertion is worded as *"the narration is exactly the literal `"G: <trigger> during task_round_1: ended the round's process group"`"*. The narrated list also starts with `_HEARTBEAT`, as every existing case asserts. Write the expected list in full: `[_HEARTBEAT, "G: …"]`.

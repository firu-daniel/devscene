# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix

1. **`task_10_plan.md` — the verification runs a test file the task neither creates nor edits.** Source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, points 1 and 4.
   Task 10's `### Targets` lists seven test files, and `tests/test_core_agreement.py` is not one of them; Task 9 owns it. The file is not a `treeGuards` entry either, so point 7 does not select it.
   **Raised against:** "and so does `tests/test_core_agreement.py`, whose check 15 now reads the new row."
   **Must hold:** No Verification bullet of Task 10 names a test file that Task 10 neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer carries out Task 10's first Verification bullet, then it runs `tests/test_core_agreement.py`, a forbidden test run on a file outside its targets.
   **Fix:** Delete that clause. To keep check 15 proved in this task, either add a real case for the `user_review` table's new row to `tests/test_core_agreement.py` and list the file under `### Targets`, or assert the row's flow, entries and narration in `tests/test_phases.py`, already a target, and leave check 15 to the Run gates phase.

2. **`task_11_plan.md` — the verification runs `tests/test_engine_run.py`, which the task does not edit.** Source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, points 1 and 4.
   Task 11's targets are `fix_plan_drive_run.py`, `fake_planning_agent.py` and `test_user_review_fix_plan_drive.py`. The bullet itself says the other suites need no edit.
   **Raised against:** "The suites that already use `fake_planning_agent.py` need no edit: `tests/test_engine_run.py` is run to show it."
   **Must hold:** No Verification bullet of Task 11 names a test file that Task 11 neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer carries out Task 11's last Verification bullet, then it runs `tests/test_engine_run.py`, a forbidden test run on a file outside its targets.
   **Fix:** Replace the bullet with a check made by reading: `git diff devscene-flow-host/tests/fake_planning_agent.py` only adds the `user-review-fix-plan-writer` answer and changes no existing agent's answer. The Run gates phase runs the other suites.

3. **`task_6_plan.md` — a Verification bullet names `tests/test_agent_prompts.py`, which the task neither creates nor edits.** Source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, point 4.
   Task 6 edits `host/agent_prompts.py`, but its targets list only `tests/test_fix_plan_dispatch.py` and `tests/test_stale_review.py`. The cases can be shown to hold only by running that file.
   **Raised against:** "`tests/test_agent_prompts.py`'s cases still hold, with no change to what they expect."
   **Must hold:** No Verification bullet of Task 6 names a test file that Task 6 neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer verifies Task 6's last bullet, then it runs `tests/test_agent_prompts.py`, a forbidden test run on a file outside its targets.
   **Fix:** Either add `tests/test_agent_prompts.py` to `### Targets` with a case for the newly public pair-rendering function, which makes the run the unit's own, or drop the bullet and leave the existing cases to the Run gates phase.

4. **`task_5_plan.md` and `task_6_plan.md` — two run-artifact names used by two host modules get no owner in `records/branch_artifacts.py`.** Source: `.claude/context/devscene-flow-host.md` → `## Shared code and constants` (*"A branch run-artifact name in the state directory that more than one module uses is owned by `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py` and imported from there"*) and `## What accompanies a new unit here`, row *"A run-artifact name more than one module uses"*.
   Task 5's `interrupted_paths` in `host/fix_plan_entry.py` and Task 6's `FixPlanExecutor` in `host/fix_plan_dispatch.py` both use `<state_dir>/plan_revisions/<branch>/` and `<state_dir>/lessons.md`. No code in `devscene-flow-host/src/` spells either name today, and the graph's `paths` carry neither the folder nor the lessons file. No task lists `records/branch_artifacts.py` as a target. A name shared by every branch still belongs there: `DOCS_NEEDS_REVIEW` is one.
   **Raised against:** Task 5: "`<state_dir>/plan_revisions/<branch>/` and `<state_dir>/lessons.md`"; Task 6: "the files named `fix_plan_<N>_*` in `<state_dir>/plan_revisions/<branch>/`, and `<state_dir>/lessons.md`."
   **Must hold:** The lessons file and the revisions folder each have one `Final` in `records/branch_artifacts.py`, and every module that uses them imports it.
   **Class:** Broken contract
   **Failure:** If the implementer builds Tasks 5 and 6 within their targets, then `lessons.md` and `plan_revisions` are spelled in two `host` modules and `records/branch_artifacts.py` holds neither name.
   **Fix:** In Task 5, add `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py` and `tests/test_branch_artifacts.py` to `### Targets`, with a Work bullet that adds the two `Final`s (for example `LESSONS_PATH = "{state_dir}/lessons.md"` and `PLAN_REVISIONS_FOLDER = "{state_dir}/plan_revisions/{branch}/"`), updates the module docstring where it says which names carry no `{branch}`, and asserts both values. State that `fix_plan_entry.py` imports them. In Task 6, add to **Depends on** that Task 5 provides them, and have `fix_plan_dispatch.py` import them.

## Should Fix

- **`task_17_plan.md` and `task_2_plan.md` — the schema validation commands are gate leg `3g`'s.** `npm run validate:graphscene-schema` (Task 17) is the command `scripts/run-gates.sh` runs as `3g`, and Task 2's `node schemas/validate.mjs validate …` is the same validator over one file. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` bars "a gate script"; whether a schema validator counts as one is not settled, and earlier reviews graded it both ways. Replace Task 17's bullet with a read of the new `-d` entry in `package.json`, and leave the validation to the Run gates phase.
- **`task_16_plan.md` lands `model.ts`'s wording before `task_17_plan.md` lands the schema's.** `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent`, item 1, puts the schema before the model, and the row for a configuration key has the model condense the schema's description. Task 17 instead words the schema "to match" the model. Move the `model.ts` doc-comment bullet to after the schema edit, or give the reason for this order in the index's **Ship order.** paragraph. Only a doc comment is affected, so this is not a Must Fix.

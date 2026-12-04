# Task plan review — round 1

verdict: FAIL
review_mode: full

All four Must Fix items from round 0 are resolved in the current text. Task 4's local route and the story index's third `Assumption:` now match `hr_copy_sync_in_var`'s heal and refusal list. The verification anchor is `hr_copy_sync_in_var()`. Tasks 2 and 4 key the answered question on the `### Workflow change (applied by hand)` heading. Tasks 7 and 8 add and register the park-point corpus check. The index has no `## Rejected findings` section, so no recorded rejection was tested this round.

## Must Fix
1. **`task_5_plan.md` and `task_6_plan.md` — the provenance spelling both tasks prescribe trips an existing tree guard**
   Task 5 has `plugin/agents/conventions-writer.md` cite the rule's provenance as `<scripts_dir>/push-branch.sh`: in the **What this task defines** "its provenance" item, in the first `**Work:**` bullet, and in the bullet the third `**Work:**` item writes. Task 6's second `**Work:**` bullet writes the same token into `plugin/agents/conventions-reviewer.md` check (3).

   `cli/test/main-repo-resolution-corpus.test.mjs` → `CASES`, row `main-repo-resolved-values-row`, forbids `/(?<!<MAIN_REPO>\/)<scripts_dir>\/push-branch\.sh/` in every `.md` file under `plugin/`. Today no plugin file matches it (`grep -rnP '(?<!<MAIN_REPO>/)<scripts_dir>/push-branch\.sh' plugin` prints nothing). The suite is a `treeGuards` entry with `covers` `plugin/**/*.md`, so `unit_loop_core.md` → `## The test-run rule` point 7 selects it for both units. Neither task names the guard, and neither tells the implementer how to spell the provenance so that the guard still passes.
   **Raised against:** Task 5: "the workflow-edit rule cites `<scripts_dir>/push-branch.sh`'s `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` header as its provenance"; Task 6: "the workflow-edit rule's provenance `<scripts_dir>/push-branch.sh` → `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE`"
   **Must hold:** The text that Tasks 5 and 6 tell their implementers to write into `plugin/agents/conventions-writer.md` and `plugin/agents/conventions-reviewer.md` passes every `treeGuards` test whose `covers` glob matches those files, `test/main-repo-resolution-corpus.test.mjs` included. Each task states the provenance spelling it requires, and that spelling does not match the forbidden pattern.
   **Class:** Wrong build
   **Failure:** If the Task 5 implementer writes the `<scripts_dir>` row exception and the new bullet as `task_5_plan.md` specifies, then the point-7 guard run of `test/main-repo-resolution-corpus.test.mjs` fails `main-repo-resolved-values-row` with `forbidden: ['plugin/agents/conventions-writer.md: /(?<!<MAIN_REPO>\/)<scripts_dir>\/push-branch\.sh/']`. The unit then either rewords the provenance in a way its plan never stated, or stops on a failing guard. Task 6 fails the same way for `plugin/agents/conventions-reviewer.md`.
   **Fix:** In `task_5_plan.md` (the **What this task defines** provenance item and the first and third `**Work:**` bullets) and in `task_6_plan.md` (the second `**Work:**` bullet and the restatement in **Depends on:**), spell the provenance so that the directory placeholder never directly precedes `/push-branch.sh`. For example: "the `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` header of `push-branch.sh` in `<scripts_dir>`". Then add a `**Verification:**` bullet to each task: `grep -rnP '(?<!<MAIN_REPO>/)<scripts_dir>/push-branch\.sh' plugin` prints nothing.

2. **`task_7_plan.md` / `task_8_plan.md` — repeats a ledger lesson: the conventions writer and reviewer state the workflow-edit rule in several places, and no static check holds them aligned**
   `harness-runs/lessons.md` → `## Agent prose`: *"When a change makes agent definitions state one rule in two places, such as a checklist and a table, the same change ships the static check that holds the two aligned."* _(taught by: feat_must_fix_definition)_.

   Tasks 5 and 6 build the same writer-and-grader pair that Tasks 2 and 3 build:
   - Task 5 states the rule in `conventions-writer.md` in three places: the `<scripts_dir>` row exception, the second **Never a process rule.** carve-out, and the new bullet labelled **`**The workflow-edit rule, in the document that owns `.github/workflows/`.**`**.
   - Task 6's check (17) grades that rule by citing the bullet's label.
   - Task 6 writes the provenance literal `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` into check (3), whose duty greps that header. Task 5 writes the same literal into the writer, and it is also the header in `cli/templates/scripts/push-branch.sh`.

   Task 7's suite covers only the park-point literals and the `**Workflow edits:**` citation, and Task 8 registers it over only the four park-point files. Nothing fails if the writer's bullet label or the header changes and check (17) or check (3) keeps the old text.
   **Raised against:** Task 7: "Add one `cli/test/` suite that fails when the workflow park point's wire literals, or the reviewer's citation of the writer's `**Workflow edits:**` item, stop agreeing across the plugin files that carry them"
   **Must hold:** The branch ships a registered static check that fails when either of these stops agreeing:
   - the conventions writer's workflow-edit bullet label and the line of `conventions-reviewer.md` check (17) that cites it;
   - the provenance header literal, across `conventions-writer.md`, `conventions-reviewer.md` and the shipped `cli/templates/scripts/push-branch.sh`.

   The check is registered over every file it reads.
   **Class:** Broken contract
   **Failure:** If a later change rewords the writer's bullet label in `plugin/agents/conventions-writer.md`, or the `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` header in `cli/templates/scripts/push-branch.sh`, then `conventions-reviewer.md` check (17) cites a label that no longer exists, or check (3)'s duty greps for a header that is gone. `/devscene:analyze`'s reviewer then grades a correct adopter document as a finding, or stops grading the rule, and every gate still passes. That is the drift the lesson exists to prevent.
   **Fix:**
   - In `task_7_plan.md`, extend **Depends on:** to restate Task 5's bullet label and the header literal, with the files each must appear in (Tasks 5 and 6 come before Task 7, so the ordering already holds).
   - Add one `test(...)` asserting that the line of `plugin/agents/conventions-reviewer.md` carrying check (17) also carries the writer's label.
   - Add one `test(...)` asserting the header literal in `plugin/agents/conventions-writer.md`, `plugin/agents/conventions-reviewer.md` and `cli/templates/scripts/push-branch.sh`.
   - In `task_8_plan.md`, add `treeGuards` entries for the files the suite now also reads.
   - Re-run the register's derivation entries for the changed target set, as `## Revision mode` requires.

## Should Fix
1. **Story index `## Context` (third `Assumption:`) and `task_4_plan.md` — the job-resume fact is still cited to the wrong code.** `cli/templates/scripts/remote-run.sh` → `hr_run_fast_forward_var` is called only inside `verb_review`'s copy setup, not on a job's resume. A resumed job reads the hand-pushed change because `devscene-run.yml` checks out the run's branch (`# THE JOB'S OWN FILES`, `ref: ${{ inputs.branch }}`). The route Task 4 writes is still correct; only the citation, and the verification bullet that greps it "for the job half", point at the wrong code. This was round 0's Should Fix 1, and it is still open.
2. **Story index `## Context` (third `Assumption:`) — on a macOS clone, the plan does not show that a sync-in runs before the park point's implementer reads `HEAD`.** `spawn_engine` runs `hr_run_copy_check_var` only when `HR_PLACEHOLDER_HOST` is `1`. Task 1's implementer runs `git show HEAD:<path>` in the run copy, so the copy must be healed before then. With `execution.scriptDrivenPlanning: true` and `P1`–`P3` resolved, `planning_entry.py` → `decide_planning_entry` returns `PlanningDone`, so no plan-round commit precedes Phase A. The heal then depends on some other `commit-on-branch.sh` call landing first, such as the setup graph's `commit_screened` ledger-flip after the answer is screened. If none does, the first resume re-parks once, and `classify_run_exit` heals the copy only after that. Name the call that heals the copy before Phase A on this path, or say that one extra park is the accepted cost.
3. **Scope register — disposition (ii), not acted on since round 0.** No derivation entry reaches the sites that route an implementer park's answered pair on resume:
   - `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 2 — resumability` case (a). Task 2 and Task 4 both cite it as what makes the `## Revision mode` sentence necessary.
   - `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py` → the writer-pairs rule, its counterpart for script-driven planning.

   Corrected derivation entry 2: add *"for the resume on the answer, every section that routes an answered clarification pair to an agent on re-entry"* to its per-candidate decision rule. Both newly reached sites are `no-change`: Override 2(a) because Task 2's sentence handles the pair, and `planning_entry.py` because `PlanningDone` precedes its writer pairs in Phase A.
4. **`task_4_plan.md` — the `**Work:**` and `**Verification:**` bullets disagree about commands.** The third `**Work:**` bullet allows commands in the question, each in its own fenced block. The sixth `**Verification:**` bullet says the new paragraph names "no command". State whether the paragraph tells the orchestrator to write fenced commands into the question file, and make the two bullets agree.

## Nice to Have
1. **`task_2_plan.md`** — the fourth `**Work:**` bullet ("confirm … edit only if needed") is still a check rather than an edit, and step 7(a)'s "human-performed infrastructure steps" wording arguably does exclude a workflow hand step. Either make the edit or move the bullet to `**Verification:**`.

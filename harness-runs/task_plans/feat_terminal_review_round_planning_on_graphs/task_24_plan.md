### Task 24 — Take the autonomous planning out of the fix-plan core and the shared lists

**Goal:** The fix-plan core serves the supervised flow and the prompts alone, and the two shared texts that describe the autonomous round's planning name the flow host.

**Depends on:** Task 23, after which the fixes half needs nothing from the sections Task 25 removes.

### Targets

- `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] The core keeps its steps, their numbers and its bindings, because the supervised fork runs them. Only what no fork does any more goes: an emit-a-summary-and-fall-through hand-off, a fork's resume of the loop in a new session, and a fork's own resumability rule entering at step 11. `cap_base` is then the `fix_round` of the last writer dispatch.
- [ ] The core's `## Dispatch blocks` and the two phrases `` `full` while `fix_round − cap_base < 2` `` and `` `fix_round − cap_base` has reached 5 `` stay byte for byte: the graph is held to them.
- [ ] `plan_orchestration_instructions_autonomous.md` → `## Autonomous-fork commit points`, the user-review list: everything from a re-screened edit and the ledger's creation to the committed fix plan and the flip of `R2` becomes one point, made by the flow host before the session goes on. The points from the fixes on stay.
- [ ] `task_plan_writing_instructions_autonomous.md` → `## Clarification channel`: the flow host also drives a user-review round up to its committed fix plan, writes that part's questions and archives a pair once it was used. **Any other origin, user-review-fix flow** no longer names Override 2(a): the fix planning's pairs are read by the flow host, and a Phase `A`/`QA`/`D` pair as today. The heading and the file format stay.

**Verification:**

- `plugin/instructions/user_review_fix_plan_writing_instructions.md`, the supervised fork, still finds every binding, step and section it names.
- `git grep -nE "Override [2-6]" -- plugin/instructions/plan_orchestration_instructions_autonomous.md plugin/instructions/task_plan_writing_instructions_autonomous.md` has no hit that names the fix-plan file.
- `git diff` shows no change under `## Dispatch blocks`.

**Deviations from plan:**

- The plan words `cap_base` as the `fix_round` of the last writer dispatch. The core says the last step-5 or step-11 writer dispatch, and that step 8's revision dispatch leaves it as it is: that dispatch raises `fix_round` alone, and a `cap_base` that followed it would keep the five-round cap from ever being reached.
- **Assumption:** step 11 now names step 4's **extend** outcome as its second way in, in place of the fork's resumability rule, because step 4 already sends **extend** there. Reversible: one clause.
- The commit-point list lost its last `gate` marks with the merged points, so the sentence that explained the mark went too.
- `claude plugin validate --strict plugin` was refused by the permission layer and did not run. That the manifest still validates rests on reading: this task changes three instruction files and no manifest or frontmatter.

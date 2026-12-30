### Task 1 — Give a workflow park point's manual step a fixed opening

**Goal:** The plan writer lists each workflow park point under the story index's `Manual setup required:` with one fixed opening, so that the run summary can recognise that step and leave it out once the change is applied and pushed.

**The form this task defines.** Each park point's `manual_setup` entry, and so its item in the story index, opens with exactly:

```
Workflow change (Task <K>): 
```

`<K>` is the park point's task number, and one space follows the colon. What comes after is free text: which file the owner changes, and that they commit it on the branch and push it. A park point has one entry, and no other manual step opens this way. A step that merely follows a workflow change, such as adding a secret, is an entry of its own without that opening.

**Where this task stops.** Task 5 reads the opening from the story index. Task 9 pins it in the corpus test. This task changes only the two agent definitions.

### Targets

- `plugin/agents/task-plan-writer.md`
- `plugin/agents/task-plan-reviewer.md`

**Work:**

- [ ] `task-plan-writer.md` → `## Process` step 5 → **Workflow edits:** → **The human step.**: state the form above as a direct instruction, with the opening in backticks spelled `` `Workflow change (Task <K>): ` ``. Keep that the owner applies and pushes the change by hand in a supervised session, and that the entry is listed under `## Context` `Manual setup required:`. Say that any other manual step, one that depends on the workflow change included, is a separate entry without that opening.
- [ ] `task-plan-reviewer.md` → **No task commits a workflow edit.**: add to the park point's **Must Fix** cases a park point with no `Manual setup required:` item opening that way with its own task number, and an item opening that way that names no park point or carries a second step. Cite the writer's item, which the bullet already names, and do not restate the form's reason.
- [ ] Keep these byte-identical in both files: `### Workflow change (applied by hand)`, `**Workflow edits:**`, `**No task commits a workflow edit.**`, and the citation of **A workflow park point, in every mode.**

**Verification:**

- `grep -n "Workflow change (Task <K>): " plugin/agents/task-plan-writer.md` prints the line of **The human step.**
- `grep -n "No task commits a workflow edit" plugin/agents/task-plan-reviewer.md` prints one line, and that line still contains `**Workflow edits:**`.
- Reading only the changed writer item, a plan with a park point as Task 12 and a secret that its workflow needs gives two entries, one of them opening `Workflow change (Task 12): `.

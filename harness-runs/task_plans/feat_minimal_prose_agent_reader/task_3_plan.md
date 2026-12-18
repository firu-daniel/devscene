### Task 3 — Apply the same reader when a task plan is written and reviewed

**Goal:** Stop the task-plan writer from planning a maintainer note into an agent, command or instruction file, and make the task-plan reviewer raise a task that asks for one as a Must Fix.

**Depends on:** Task 1, which puts the reader definition into the writers' minimal-prose entry. This task carries the same definition, byte for byte:

```markdown
The reader of an agent, command or instruction file is the agent that runs it, never a person who edits the harness or wants to learn how it works: a sentence stays only if that agent would do something different without it. A sentence that reads like documentation but changes what that agent does stays, stated as a direct instruction. A maintainer note or a description of how a feature works goes in the project's documentation, never in one of these files, and is not written at all when nobody needs it. A README in the plugin's directories is written for people, so this definition does not apply to it.
```

The reviewer also carries the **refusal sentence**, the same one Task 2 gives the diff reviewers:

```markdown
Naming a maintainer as the reader of text in an agent, command or instruction file never clears that text.
```

**Background.** The reviewer's check already grades text beyond what the reader must do as a Must Fix, with its row in `### Must Fix triggers`, so no grade or row changes. Task 4 adds the static check that reads the text written here.

### Targets

- `plugin/agents/task-plan-writer.md`
- `plugin/agents/task-plan-reviewer.md`

**Work:**

- [ ] In `plugin/agents/task-plan-writer.md` → `## Process` step 5, in the bullet opening `**Agent, command and instruction files:**`, insert the definition directly after the bullet's first sentence, which ends `the facts it needs to do that, and every edge case.`. The bullet stays on one line.
- [ ] In the same bullet's last sentence, change `plan it into developer documentation or the code` to `plan it into the project's documentation or the code`, so that the bullet uses one name for that place.
- [ ] In `plugin/agents/task-plan-reviewer.md` → `### Completeness (Must Fix)`, in the bullet opening `**No text without a reader.**`, insert the definition, one space, then the refusal sentence directly after the sentence that ends `naming the task file and the bullet.`. The bullet stays on one line.
- [ ] In the same bullet, change `moves behaviour worth recording to developer documentation or the code` to `moves behaviour worth recording to the project's documentation or the code`. Keep its closing sentence, `Background the task gives its implementer is not a finding.`

**Verification:**

- `git grep -nF 'is the agent that runs it, never a person who edits the harness' -- plugin/agents/task-plan-writer.md plugin/agents/task-plan-reviewer.md` lists each file once, on the bullet named above.
- `git grep -n 'developer documentation' -- plugin` prints nothing.
- Read the reviewer's bullet against a task that asks an instruction file to say who cites one of its sections: the bullet makes it a Must Fix, and naming a maintainer as the reader does not clear it.

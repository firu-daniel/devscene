### Task 2 — Grade added prose by the same reader in the finding grades and the three diff reviewers

**Goal:** Make a maintainer note added to an agent, command or instruction file a Must Fix for every reviewer that grades added prose, and stop a reviewer from clearing it by naming a maintainer as its reader.

**Depends on:** Task 1, which puts the reader definition into the writers' minimal-prose entry. This task carries the same definition, byte for byte:

```markdown
The reader of an agent, command or instruction file is the agent that runs it, never a person who edits the harness or wants to learn how it works: a sentence stays only if that agent would do something different without it. A sentence that reads like documentation but changes what that agent does stays, stated as a direct instruction. A maintainer note or a description of how a feature works goes in the project's documentation, never in one of these files, and is not written at all when nobody needs it. A README in the plugin's directories is written for people, so this definition does not apply to it.
```

It also adds the **refusal sentence**, which only graders carry:

```markdown
Naming a maintainer as the reader of text in an agent, command or instruction file never clears that text.
```

**Background.** Added text beyond what the reader must do is already graded Must Fix in all four files, so no grade changes: what was missing is who the reader is. The other reviewers grade by `finding_grades.md` and get the definition from there. Task 3 does the task-plan writer and reviewer. Task 4 adds the static check that reads the text written here.

### Targets

- `plugin/instructions/finding_grades.md`
- `plugin/agents/branch-reviewer.md`
- `plugin/agents/layer-reviewer.md`
- `plugin/agents/skeptic-reviewer.md`

**Work:**

- [ ] In `plugin/instructions/finding_grades.md` → `## Calibration`, insert one paragraph between the heading and the table, on one line: the definition, one space, then the refusal sentence. Keep every table row byte-identical.
- [ ] In `plugin/agents/branch-reviewer.md`, in the paragraph opening `**Prose volume — the receiving side.**`, insert the definition, one space, then the refusal sentence directly after the sentence that ends `and give the instruction that replaces it or say that none does.` and before `Non-rule prose the change adds to a conventions document`. The paragraph stays on one line.
- [ ] Make the same insertion in `plugin/agents/layer-reviewer.md` and `plugin/agents/skeptic-reviewer.md`, so that the paragraph stays byte-identical in all three files.
- [ ] Leave the rest of each paragraph, the `### Must Fix triggers` tables and the grade given to other prose as they are.

**Verification:**

- `git grep -nF "Naming a maintainer as the reader of text in an agent, command or instruction file never clears that text." -- plugin` lists each of the four targets once.
- The line opening `**Prose volume — the receiving side.**` is the same text in the three reviewers.
- `git diff -- plugin/instructions/finding_grades.md` shows only the added paragraph and its blank line.
- Read the result as a grader would: a note saying which tools parse a file, added to an agent definition, meets the Must Fix grade, while the same note added to `plugin/hooks/README.md` does not.

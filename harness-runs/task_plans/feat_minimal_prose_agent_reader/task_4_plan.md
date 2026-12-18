### Task 4 — Hold the reader definition identical across its copies in the direct-instruction suite

**Goal:** Make `direct-instruction-corpus` fail when a file that states the bar loses the reader definition, words it differently, or, in a grader, drops the sentence that refuses a maintainer as the reader.

**Depends on:** Tasks 1, 2 and 3, which write the text this suite reads. The exact strings are:

The **reader definition**, one line:

```markdown
The reader of an agent, command or instruction file is the agent that runs it, never a person who edits the harness or wants to learn how it works: a sentence stays only if that agent would do something different without it. A sentence that reads like documentation but changes what that agent does stays, stated as a direct instruction. A maintainer note or a description of how a feature works goes in the project's documentation, never in one of these files, and is not written at all when nobody needs it. A README in the plugin's directories is written for people, so this definition does not apply to it.
```

The **refusal sentence**:

```markdown
Naming a maintainer as the reader of text in an agent, command or instruction file never clears that text.
```

Where each stands:

| File | What it carries |
|---|---|
| `plugin/agents/layer-implementer.md` | under `## Minimal prose — every line carries a rule`, the whole line `**Who the reader is.** ` followed by the definition |
| `plugin/instructions/finding_grades.md` | under `## Calibration`, the whole line: the definition, one space, the refusal sentence |
| `plugin/agents/branch-reviewer.md`, `plugin/agents/layer-reviewer.md`, `plugin/agents/skeptic-reviewer.md` | in the line opening `**Prose volume — the receiving side.**`: the definition, one space, the refusal sentence |
| `plugin/agents/task-plan-reviewer.md` | in the line opening `- **No text without a reader.**`: the definition, one space, the refusal sentence |
| `plugin/agents/task-plan-writer.md` | in the bullet opening `**Agent, command and instruction files:**`: the definition alone |

**Background.** `conventions-writer.md`, `conventions-reviewer.md` and `analyze.md` carry the implementer's section, and `cli/test/minimal-prose-corpus.test.mjs` already holds those copies byte-identical to it, so this suite checks the implementer's line only. The suite's existing `treeGuards` entries in `devscene.config.json` (`plugin/agents/*.md` and `plugin/instructions/finding_grades.md`) already cover every file it reads, so no registration changes. This task edits no plugin file: a mismatch between the strings above and the tree is reported, not fixed here.

### Targets

- `cli/test/direct-instruction-corpus.test.mjs`

**Work:**

- [ ] Add one constant for the definition and one for the refusal sentence, each written out literally. Extend the header's rule sentence to say that every definition stating the rule names the same reader, and that the implementer's copy stands for the three other copies of its section, which the minimal-prose suite holds identical.
- [ ] Add the implementer's line and the `finding_grades.md` line to `GRADE_LINES`, so that `checkGradeLine` holds each as one whole line under its heading.
- [ ] For the three `PARAGRAPH_FILES`, the plan reviewer and the plan writer, assert that the one line holding `MAY_STAY` also holds the definition, followed by the refusal sentence in every file but the writer. The failure message names the file and the missing text.
- [ ] Add drift cases through the existing `DRIFT_CASES` and `replaceOnce`, editing text in memory only: a person added as a reader in the writer's definition; the refusal sentence dropped in the plan reviewer and in one diff reviewer; the implementer's line moved out of its section; the refusal sentence dropped from the `finding_grades.md` line.
- [ ] Keep every existing assertion and drift case.

**Verification:**

- `npm test --workspace cli -- test/direct-instruction-corpus.test.mjs`, run from the repository root, exits zero with every case passing.
- Each new drift case matches the assertion message of the check its title names.
- The suite writes nothing to disk.

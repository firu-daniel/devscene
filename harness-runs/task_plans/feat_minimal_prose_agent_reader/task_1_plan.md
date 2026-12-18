### Task 1 — Define the reader in the four copies of the minimal-prose entry

**Goal:** Make every agent and command that carries the `## Minimal prose — every line carries a rule` section judge a sentence in an agent, command or instruction file by one reader only: the agent that runs the file.

**What this task adds.** One new paragraph, on one line, with exactly this text:

```markdown
**Who the reader is.** The reader of an agent, command or instruction file is the agent that runs it, never a person who edits the harness or wants to learn how it works: a sentence stays only if that agent would do something different without it. A sentence that reads like documentation but changes what that agent does stays, stated as a direct instruction. A maintainer note or a description of how a feature works goes in the project's documentation, never in one of these files, and is not written at all when nobody needs it. A README in the plugin's directories is written for people, so this definition does not apply to it.
```

**Where this task stops.** The text after `**Who the reader is.** ` is the **reader definition**. Task 2 carries it into the finding grades and the diff reviewers, Task 3 into the task-plan writer and reviewer, and Task 4 adds the static check over it. This task edits none of those files.

### Targets

- `plugin/agents/layer-implementer.md`
- `plugin/agents/conventions-writer.md`
- `plugin/agents/conventions-reviewer.md`
- `plugin/commands/analyze.md`

**Work:**

- [ ] In `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`, insert the paragraph above between the paragraph opening `**Agent, command and instruction files take the stricter bar:**` and the one opening `**A conventions document carries no non-rule prose**`, with one blank line on each side. Keep it a separate paragraph: the line before it stays byte-identical.
- [ ] Insert the same paragraph at the same place in `plugin/agents/conventions-writer.md`, `plugin/agents/conventions-reviewer.md` and `plugin/commands/analyze.md`, so that the whole section stays byte-identical in all four files.
- [ ] Change nothing else in the section. The paragraph opening `**The test — delete the line: who now reaches the wrong answer?**` keeps its wording, because conventions documents, code comments, the lessons ledger and the root instruction file are still judged by it.

**Verification:**

- `git grep -nF '**Who the reader is.** The reader of an agent, command or instruction file is the agent that runs it' -- plugin` lists each of the four targets once and no other file.
- `git diff -- plugin` shows, in each target, only the added paragraph and its blank line.
- The four sections, read from the heading to the next `## ` heading, are the same text.

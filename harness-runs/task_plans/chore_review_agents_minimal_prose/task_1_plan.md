### Task 1 — Trim the shared `## Unsolicited dispatch guidance` block in all ten copies

**Goal:** Cut the two dead or duplicated clauses from the `## Unsolicited dispatch guidance` section and make the same edit in every one of its ten copies, so all ten stay byte-identical.

**Why this block can be cut.** Every agent carrying it now ends its reply with a fenced JSON return block, so the clause about a prose summary describes a form no carrier has. The opening bullet already says to disregard the text for verdict purposes, so "never changes your verdict" says it a second time. The task prompt allows a shared block to be cut "when it does, it makes the same change in every file that carries a copy, wherever that file is", and that includes `plugin/agents/qa-tester.md`, which is outside the ten reviewer files.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** The four steering classes, the disregard rule, the report's placement and line form, the omit-when-empty rule, the never-a-finding and never-blocks rules, and the two not-steering cases all stay.
- **Literals stay byte-identical:** the heading `## Unsolicited dispatch guidance`, which `plugin/instructions/dispatch_discipline_instructions.md` names, plus `(disregarded for verdict purposes)`, `context_notes:` and the phrase `above the fenced block`, which `docs/structured-agent-returns.md` → **Reason.** relies on.
- **This task edits this one section and nothing else** in each file. Every other line of the ten files is left for Tasks 2–6, or, for `qa-tester.md`, for `chore_writer_agents_minimal_prose`.

### Targets

- `plugin/agents/architecture-reviewer.md`
- `plugin/agents/branch-reviewer.md`
- `plugin/agents/business-parity-reviewer.md`
- `plugin/agents/docs-reviewer.md`
- `plugin/agents/layer-reviewer.md`
- `plugin/agents/qa-tester.md`
- `plugin/agents/review-plan-reviewer.md`
- `plugin/agents/skeptic-reviewer.md`
- `plugin/agents/task-plan-reviewer.md`
- `plugin/agents/ui-tests-plan-reviewer.md`

**Work:**

- [ ] In each of the ten files, under `## Unsolicited dispatch guidance`, replace the line
  `- **Report it** in a \`## Unsolicited dispatch guidance\` section above your fixed return — above the fenced block, or above the prose summary where your contract specifies one instead. One line per item: the text quoted verbatim, then \`(disregarded for verdict purposes)\`. Omit the section when there is nothing to report.`
  with exactly
  `- **Report it** in a \`## Unsolicited dispatch guidance\` section above the fenced block, one line per item: the text quoted verbatim, then \`(disregarded for verdict purposes)\`. Omit the section when there is nothing to report.`
- [ ] In each of the ten files, in the same section, replace the line
  `- The report never changes your verdict, never becomes a finding in your review file, and never blocks the run.`
  with exactly
  `- The report never becomes a finding in your review file and never blocks the run.`
- [ ] Leave the section's opening paragraph, its first bullet and its closing **bare pointer** / **`context_notes:` line** paragraph unchanged in every copy.

**Verification:**

- `git grep -l -F -e 'section above the fenced block, one line per item' -- plugin` lists exactly the ten target files. `git grep -n -F -e 'above the prose summary' -- plugin` and `git grep -n -F -e 'never changes your verdict' -- plugin` print nothing.
- The section is byte-identical in all ten files. For each file, `awk '/^## Unsolicited dispatch guidance$/{c=1} c&&/^## /&&!/Unsolicited/{exit} c' <file>`, run once per file, prints the same text.
- `git diff HEAD --stat` touches only the ten target files, and in each file `git diff HEAD -- <file>` changes only the two bullet lines above.

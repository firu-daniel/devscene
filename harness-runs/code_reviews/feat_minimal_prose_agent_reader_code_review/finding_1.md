### 1. The reader definition can be read as covering the project's root instruction file

**File:** `plugin/commands/analyze.md` → `## Minimal prose — every line carries a rule` — "A README in the plugin's directories is written for people, so this definition does not apply to it."

The same sentence stands in nine more plugin files and in the suite's constant, all listed under **Fix**.

The task prompt keeps the current test for "the project's root instruction file": a person who edits the code is a reader that file is written for. The new definition covers "an agent, command or instruction file" and exempts only a README. The section it joins calls the other file "the adopter's auto-loaded root instruction file", so the words "instruction file" match it. `plugin/commands/analyze.md` → `## Steps` applies this whole section to every line it composes for `.claude/CLAUDE.md`. Read that way, the definition refuses a person as a reader of that file, which the prompt rules out. In `plugin/instructions/finding_grades.md` the definition stands with no scope paragraph to correct the reading.

This was confirmed by reading the files, not by running an agent on them. No wrong result was observed, so it is a Should Fix.

**Fix:** replace the definition's last sentence,

```text
A README in the plugin's directories is written for people, so this definition does not apply to it.
```

with this one, byte for byte the same in every file:

```text
This definition does not apply to a README in the plugin's directories or to the project's root instruction file: people read those too.
```

Change it once in each of these files, and leave the rest of each line as it is:

- `plugin/agents/layer-implementer.md`
- `plugin/agents/conventions-writer.md`
- `plugin/agents/conventions-reviewer.md`
- `plugin/commands/analyze.md`
- `plugin/instructions/finding_grades.md`
- `plugin/agents/branch-reviewer.md`
- `plugin/agents/layer-reviewer.md`
- `plugin/agents/skeptic-reviewer.md`
- `plugin/agents/task-plan-writer.md`
- `plugin/agents/task-plan-reviewer.md`
- `cli/test/direct-instruction-corpus.test.mjs`, at the end of the `READER` constant

The plugin text and the `READER` constant must change together: the suite fails while only one of them has changed. No other assertion or drift case in the suite quotes the replaced sentence.

**Verification:**

- `git grep -nF "is written for people, so this definition does not apply to it" -- plugin cli` prints nothing.
- `git grep -cF "or to the project's root instruction file: people read those too." -- plugin cli` lists the eleven files above, each with a count of 1.
- `npm test --workspace cli -- test/direct-instruction-corpus.test.mjs`, the suite this fix edits, exits zero.

**Deviations from plan:**

- **`plugin` layer pass, evidence downgrade:** this pass changed the ten `plugin/` files only. The `READER` constant in `cli/test/direct-instruction-corpus.test.mjs` is outside its path and belongs to the unit's `cli` pass. Until that lands, two of the three checks above are not met:
  - The old-sentence grep still prints the suite's `READER` line, and the new-sentence grep lists the ten plugin files, each with a count of 1, but not the suite.
  - `npm test --workspace cli -- test/direct-instruction-corpus.test.mjs` exits 1 with 11 failing tests, each comparing the new plugin text with the old `READER`: the five "names the agent that runs the file as its reader" tests, the reader lines of `layer-implementer.md` and `finding_grades.md`, and the four drift cases that edit or match those lines. The `cli` pass must rerun this suite after changing `READER`.
- **`cli` layer pass, downgrade closed:** this pass changed `READER`, then ran all three checks above, and all three are met.

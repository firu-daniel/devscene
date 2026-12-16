### Task 3 — Carry the entry in `conventions-writer` and `/devscene:analyze`

**Goal:** Make the conventions writer, and the `/devscene:analyze` session that composes `.claude/CLAUDE.md`'s two sections, work under the same `## Minimal prose — every line carries a rule` entry that `plugin/agents/layer-implementer.md` carries, worded identically. Also correct the writer's statements that this branch makes false.

**Depends on:**

- **Task 2**, which leaves the source section in `plugin/agents/layer-implementer.md`: the heading line `## Minimal prose — every line carries a rule` and every line after it up to, but not including, `## Read first`. Copy that text byte-for-byte, with no rewording, rewrapping or trimming. **Task 6's** test compares each copy with the source from the heading up to the next `## ` heading and fails on any difference. If the source text disagrees with what Task 2's plan states, the source file wins.
- **Task 1**, which gives the shared skeleton `cli/templates/claude/context/conventions.md` a rule block. After Task 1 the shared cross-layer skeleton carries a rule block and the generic-layer skeleton (`cli/templates/claude/context/layer.md`) still carries none.

**Where this task stops.** The reviewer's copy and its checks are **Task 4's**. The Must Fix grade is **Task 5's**. Neither of these two files may carry a Must Fix grading phrase or cite `finding_grades.md`: they grade nothing, and `cli/test/must-fix-triggers-corpus.test.mjs` would demand a triggers table. No conventions document is edited.

### Targets

- `plugin/agents/conventions-writer.md`
- `plugin/commands/analyze.md`

**Work:**

- [ ] `conventions-writer.md`: insert the copied section as a new `##` section directly before `## The document`. Then delete the `## House rules` paragraph `**Minimal prose.** State the rule, not the argument for it — in the document you write as well.`, which the entry supersedes. Every other house rule stays.
- [ ] `conventions-writer.md` → `## Invocation contract`, the **Corpus review findings** bullet: change the corpus check-id range from `` `C1`–`C6` `` to `` `C1`–`C7` ``. `C7` is the corpus check Task 4 adds, "Non-rule prose across the set". Leave the rest of the bullet unchanged.
- [ ] `conventions-writer.md` → `### Return fields` → `prior_rule_block`: change the parenthetical `(the shipped generic-layer and shared cross-layer skeletons carry none, so `none` is an ordinary answer and not a defect)` to `(the shipped generic-layer skeleton carries none, so `none` is an ordinary answer and not a defect)`. The shared skeleton's new block (Task 1) is now a rule block the writer keeps, under the existing **Keep the block between `**What belongs here**` and the generic example** bullet.
- [ ] `analyze.md`: insert the copied section as a new `##` section between `## Context` and `## Steps`. Keep each paragraph on **one line** exactly as the source has it, even though the rest of this file is hard-wrapped. The copy must be byte-identical. In step 4's `(4b)`, the paragraph opening "**The two sections this session composes are bound by the writer's own content rules, by reference.**": after the sentence that has the session read `${CLAUDE_PLUGIN_ROOT}/agents/conventions-writer.md` → `## The document` and `## House rules` and apply both, add one sentence: `Apply `## Minimal prose — every line carries a rule` above to every line you compose.` Leave the rest of `(4b)` unchanged.
- [ ] Add no line coordinate to either file. Change no field name, dispatch key or quoted wire literal: `Reviewer finding not applied — `, `Layer-writer divergence — ` and the `prior_*` names stay as they are.

**Verification:**

- `grep -c '^## Minimal prose — every line carries a rule$' plugin/agents/conventions-writer.md plugin/commands/analyze.md` prints `1` for each file.
- Diff each copy against the source. For each of the two files, extract the section (`awk '/^## Minimal prose — every line carries a rule$/{c=1} c&&/^## /&&!/Minimal prose/{exit} c' <file>`), do the same for `plugin/agents/layer-implementer.md`, and compare: no difference.
- `grep -n 'Minimal prose\.\*\*' plugin/agents/conventions-writer.md` finds nothing. `grep -n 'C1`–`C6' plugin/agents/conventions-writer.md` finds nothing.
- `grep -n 'Must Fix\|finding_grades' plugin/agents/conventions-writer.md` finds nothing.

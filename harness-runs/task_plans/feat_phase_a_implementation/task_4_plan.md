### Task 4 — `branch-reviewer` and `skeptic-reviewer` judge every `**Assumption:**` line

**Goal:** Both end-of-branch reviewers read every `**Assumption:**` line the branch's implementers recorded and judge each against the diff, without opening whole per-task files — so an implementer's assume-and-proceed decision is reviewed at branch level.

**Depends on:** Task 3, which fixes the record: one line per assumption, opening with the literal `**Assumption:** ` (bold label, colon, one space), under the per-task file's `**Deviations from plan:**` in `<state_dir>/task_plans/<branch>/task_<N>_plan.md`. This task reads that literal and nothing else of the record; it changes nothing in `layer-implementer`.

**Where this task stops.** It adds one sentence to each reviewer's step 2. Task 6 adds the static check that holds that sentence and the literal aligned across the three agents. Putting the branch review itself on a graph is Phase B's own item.

### Targets

- `plugin/agents/branch-reviewer.md` → `## Process` (or the numbered list holding) step 2, *"**Read the task prompt** at …"*
- `plugin/agents/skeptic-reviewer.md` → the numbered list's step 2, *"**Read the task prompt** (…)"*

**Work:**

- [ ] In each file, after step 2's existing *"Open a per-unit body at `<state_dir>/task_plans/<branch>/task_<N>_plan.md` only where that unit's … intent is unclear."* sentence, append this sentence, **byte-identical in both files** (`.claude/context/plugin.md` → `## Writing agent prose`, *"A block several agents carry is one wording, copied byte-for-byte"*): `Then grep \`<state_dir>/task_plans/<branch>/\` for every line opening \`**Assumption:** \` — an implementer's recorded assumption — and judge each against the diff: one the diff does not implement as stated, or that settles a high-stakes, irreversible or security choice, is a finding against the unit whose file carries it.`
- [ ] Leave each file's existing *"only where that unit's intent is unclear"* rule intact: the grep reads the assumption lines, never a whole per-task file.
- [ ] Grade such a finding by each reviewer's own grading rules — add no severity to the sentence; the `must-fix` definition and its triggers stay `plugin/instructions/finding_grades.md`'s.

**Verification:**

- `grep -c "every line opening \`\*\*Assumption:\*\* \`" plugin/agents/branch-reviewer.md plugin/agents/skeptic-reviewer.md` reports the sentence in both files; reading the two hits side by side shows the same bytes (Task 6's check makes this permanent).
- Neither file's frontmatter `tools:` list changes.

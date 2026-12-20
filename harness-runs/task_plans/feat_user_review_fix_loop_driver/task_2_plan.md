### Task 2 — Have the layer reviewer judge the implementer's recorded assumptions

**Goal:** Make `layer-reviewer` judge every assumption the implementer recorded for the unit it reviews.

`layer-implementer` settles a small, reversible gap itself. It records the choice in the unit's detail file, under `**Deviations from plan:**`, as a line opening `**Assumption:** `. In a task run the branch reviewers judge those lines later. A user-review round has no branch review, so nobody judges them. Today `layer-reviewer` step 1 also calls every `**Deviations from plan:**` sub-bullet intended and never to be flagged.

The wording to match is the branch reviewers' (`plugin/agents/branch-reviewer.md` step 2): an assumption is a finding when the diff does not implement it as stated, or when it settles a high-stakes, irreversible or security choice.

**Where this task stops.** The definition is shared by every flow that reviews a unit, so the rule is stated once, with no mode named. The test that holds the literal aligned is Task 3's. It reads the literal `` `**Assumption:** ` `` in `layer-reviewer.md`.

### Targets

- `plugin/agents/layer-reviewer.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] `layer-reviewer.md` → `## Process` step 1: keep that a `**Deviations from plan:**` sub-bullet is intended, and except each line opening `` `**Assumption:** ` ``. Instruct the reviewer to judge each such line against the diff, as a Must Fix when the diff does not implement it as stated, or when it settles a high-stakes, irreversible or security choice.
- [ ] The same file → `## Checklist` → **Do NOT flag:**: make the bullet about documented deviations agree with that exception, without stating the rule a second time.
- [ ] The same file → `### Must Fix triggers`: add one row for a recorded assumption that fails that test, with the class `Broken contract`, and make sure no group row also contains it.
- [ ] `task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`, the `layer-implementer` bullet: delete the clause `, where the branch reviewers judge it against the diff`, and add nothing in its place. Who judges a line changes nothing this file's readers do. Keep the rest of the sentence, with its `` `**Assumption:** ` `` literal, which `cli/test/assumption-line-corpus.test.mjs` requires there.

**Verification:**

- `layer-reviewer.md` states the rule in step 1 only; the **Do NOT flag:** bullet and the trigger row name it without restating it.
- The trigger appears in exactly one row of `### Must Fix triggers`.
- `grep -n "Assumption:" plugin/agents/layer-reviewer.md` prints the literal with its two asterisks on each side and the space after it.
- The `layer-implementer` bullet of `task_plan_writing_instructions_autonomous.md` names no reviewer and still holds the same literal.

**Deviations from plan:**

- Step 1 of `layer-reviewer.md` grades a failing assumption as "a finding graded by its `### Must Fix triggers` row" instead of spelling `Must Fix` as the grade. `cli/test/must-fix-triggers-corpus.test.mjs` reports a line that spells the grade as uncovered unless its `OWN_ROWS` names that line, and that file is outside this layer. The grade is still Must Fix, through the new row.

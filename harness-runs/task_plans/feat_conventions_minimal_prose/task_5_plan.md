### Task 5 — Grade non-rule prose added to a conventions document as Must Fix in `finding_grades.md` and the three Prose-volume reviewers

**Goal:** Every reviewer that grades its findings grades non-rule prose that a change adds to a conventions document as **Must Fix**. Every grader reads `plugin/instructions/finding_grades.md` before grading: `architecture-reviewer`, `branch-reviewer`, `business-parity-reviewer`, `layer-reviewer`, `qa-tester`, `review-plan-reviewer`, `skeptic-reviewer`, `task-plan-reviewer`, `test-fix-plan-writer`, `ui-tests-plan-reviewer` and `user-review-fix-plan-writer`, each with "Grade every finding by it". So the grade lives there once. The three reviewers whose **Prose volume — the receiving side.** paragraph sends other prose to Should Fix get the carve-out, so they do not give a second answer.

**Depends on:** Task 2, whose entry in `plugin/agents/layer-implementer.md` defines non-rule prose with the literal below. Graders do not read that agent, so the definition is repeated here byte-for-byte. **Task 6's** test holds the two copies equal. The literal is:

`a sentence that is not itself a rule: the argument for a rule, narrative, a description of the current code, several citations for one fact, or a rule restated from the document that owns it`

The same entry states what is never non-rule prose, in two sentences this task also repeats byte-for-byte, because a grader must exempt exactly what the conventions reviewer's check (18) exempts (Task 4 points (18) at that entry):

- the **point-of-use sentence**: `A conventions document may carry the one sentence a reader needs to apply the rule correctly at the point of use.`
- the **exemption literal**: ``The document contract's required parts are never non-rule prose: the `> **Read this when:**` banner, the example, each rule's provenance, the document-level provenance line with any closing clause naming a hand edit, the `## Not determined` entries, and the rule block kept from the shipped skeleton.``

Without them a grader would raise a Must Fix against a `## Not determined` entry or an `edited by hand after #<number>` provenance clause that `plugin/agents/conventions-writer.md` → `## The document` requires.

**Where this task stops.** The conventions reviewer grades nothing and is **Task 4's**. This task edits no file in `finding_grades.md`'s `## Who may cite this` roster except the three reviewers named in Targets, adds no citer, and edits no conventions document. Keep these lines held by `cli/test/direct-instruction-corpus.test.mjs` byte-identical:

- the bullet `- A sentence that only describes the project and has become false, including a stale count, unless the change adds it to an agent, command or instruction file.`;
- the two existing `## Calibration` rows for agent, command and instruction files;
- each reviewer's existing row `| Each **Prose volume** addition to an agent, command or instruction file | Broken contract |`.

### Targets

- `plugin/instructions/finding_grades.md`
- `plugin/agents/layer-reviewer.md`
- `plugin/agents/branch-reviewer.md`
- `plugin/agents/skeptic-reviewer.md`

**Work:**

- [ ] `finding_grades.md` → `## Calibration`: append these two rows at the end of the table, exactly:

  ```
  | A change adds non-rule prose to a conventions document — a sentence that is not itself a rule: the argument for a rule, narrative, a description of the current code, several citations for one fact, or a rule restated from the document that owns it. A conventions document may carry the one sentence a reader needs to apply the rule correctly at the point of use. The document contract's required parts are never non-rule prose: the `> **Read this when:**` banner, the example, each rule's provenance, the document-level provenance line with any closing clause naming a hand edit, the `## Not determined` entries, and the rule block kept from the shipped skeleton. | Must Fix, **Broken contract**: "If <reader> loads <document>, then it reads <quoted sentence>, which states no rule it applies." |
  | A task or finding asks for such prose. | Must Fix, **Wrong build**: "If the implementer follows <task or finding>, then <document> gains <quoted sentence>, which states no rule its reader applies." |
  ```

  The first row's first cell carries the definition literal, the point-of-use sentence and the exemption literal, each byte-identical to Task 2's entry: `## Calibration` is the one place a grader reads what is and is not non-rule prose. The second row's "such prose" refers to the first row and takes its exemptions.
- [ ] `finding_grades.md` → `## Never a Must Fix on its own`: add this line on its own, directly under the heading and above the bullet list, separated by blank lines: `Non-rule prose a change adds to a conventions document is never on this list, whether the sentence is true or false: `## Calibration` grades it.` Leave every bullet of the list unchanged.
- [ ] In each of the three reviewers, the **Prose volume — the receiving side.** paragraph must stay byte-identical across all three, because `direct-instruction-corpus` compares them. Make the same two edits in each:
  - in its opening sentence, change `the definition files an agent loads, the standing tracked artifacts under `<state_dir>`, code comments` to `the definition files an agent loads, conventions documents, the standing tracked artifacts under `<state_dir>`, code comments`;
  - directly after the sentence ending `quote it, and give the instruction that replaces it or say that none does.`, insert `Non-rule prose the change adds to a conventions document (`finding_grades.md` → `## Calibration`, which also names the text that is never such prose) is a **Must Fix** too: quote it, and give the rule it stands in for as a direct instruction, or say that none does.`

  The following `Any other prose no reader test keeps is padding: **Should Fix**…` sentence stays as it is.
- [ ] In each of the three reviewers' `### Must Fix triggers` tables, add this row directly below the existing **Prose volume** row: `| Each **Prose volume** non-rule sentence added to a conventions document | Broken contract |`.
- [ ] Add no line coordinate. Add no new grading phrase outside the paragraph and row above, so `cli/test/must-fix-triggers-corpus.test.mjs` finds every graded line covered.

**Verification:**

- `grep -c 'a sentence that is not itself a rule: the argument for a rule, narrative, a description of the current code, several citations for one fact, or a rule restated from the document that owns it' plugin/instructions/finding_grades.md` prints `1`.
- `grep -h '^\*\*Prose volume — the receiving side\.\*\*' plugin/agents/layer-reviewer.md plugin/agents/branch-reviewer.md plugin/agents/skeptic-reviewer.md | sort -u | wc -l` prints `1`, and that line contains `Non-rule prose the change adds to a conventions document` and `which also names the text that is never such prose`.
- `grep -c 'required parts are never non-rule prose' plugin/instructions/finding_grades.md` prints `1`.
- `grep -c 'non-rule sentence added to a conventions document | Broken contract' plugin/agents/layer-reviewer.md plugin/agents/branch-reviewer.md plugin/agents/skeptic-reviewer.md` prints `1` for each.
- Read the result as a grader would. A diff that adds *"We chose `Reporter` because a test can diff it"* to a conventions document completes the failure sentence of the new **Broken contract** row. No line of `finding_grades.md` or of the three paragraphs grades that sentence lower. A diff that adds a `## Not determined` entry, or ends a document-level provenance line with `edited by hand after #<number>`, completes no failure sentence: the row's exemption literal names both as never non-rule prose.

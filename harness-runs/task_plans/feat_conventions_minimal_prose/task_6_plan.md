### Task 6 — Add the `minimal-prose-corpus` test holding the entry copies, the definition and the grade lines

**Goal:** Ship the static check that holds the one rule, now stated in several files, aligned. The four copies of `## Minimal prose — every line carries a rule` stay byte-identical, the non-rule-prose definition stays one literal wherever it appears, and the conventions reviewer's checks, the Must Fix grade lines and the shared skeleton's rule block stay present and in their sections. A change that states one rule in several agent definitions ships such a check (`harness-runs/lessons.md` → `## Agent prose`, "When a change makes agent definitions state one rule in two places").

**Depends on:**

- **Task 1** — `cli/templates/claude/context/conventions.md` carries, between the `**What belongs here**` line and the `**One generic example — the shape a rule takes here**` line, a block whose heading line is `**One harness rule, kept whatever else this document says**`. Its bullet holds the definition literal, the point-of-use sentence, the exemption literal and the phrase `one a person or an agent makes by hand`.
- **Task 2** — `plugin/agents/layer-implementer.md` carries the **source** section: the line `## Minimal prose — every line carries a rule` and every line after it up to the next line starting `## `. That section holds the definition literal, the point-of-use sentence, the exemption literal and the line `**The test — delete the line: who now reaches the wrong answer?**` at the start of a paragraph.
- **Task 3** — `plugin/agents/conventions-writer.md` and `plugin/commands/analyze.md` each carry that section once, byte-identical to the source.
- **Task 4** — `plugin/agents/conventions-reviewer.md` carries the section once, byte-identical. It also has a line opening `18. **Every line carries a rule.**` that contains `` `## Minimal prose — every line carries a rule` ``, and a line opening `C7. **Non-rule prose across the set**` that contains `check (18)`.
- **Task 5** — `plugin/instructions/finding_grades.md` carries, as whole lines:
  - under `## Calibration`, the row beginning `| A change adds non-rule prose to a conventions document — ` (holding the definition literal, the point-of-use sentence, the exemption literal and `Must Fix, **Broken contract**`) and the row `| A task or finding asks for such prose. | Must Fix, **Wrong build**: "If the implementer follows <task or finding>, then <document> gains <quoted sentence>, which states no rule its reader applies." |`;
  - under `## Never a Must Fix on its own`, the line ``Non-rule prose a change adds to a conventions document is never on this list, whether the sentence is true or false: `## Calibration` grades it.``

  It also leaves `plugin/agents/layer-reviewer.md`, `branch-reviewer.md` and `skeptic-reviewer.md` each with the whole line `| Each **Prose volume** non-rule sentence added to a conventions document | Broken contract |` under `### Must Fix triggers`, and a line opening `**Prose volume — the receiving side.**` that contains `Non-rule prose the change adds to a conventions document` and `which also names the text that is never such prose`.

The definition literal is exactly: `a sentence that is not itself a rule: the argument for a rule, narrative, a description of the current code, several citations for one fact, or a rule restated from the document that owns it`.

The point-of-use sentence is exactly: `A conventions document may carry the one sentence a reader needs to apply the rule correctly at the point of use.`

The exemption literal is exactly: ``The document contract's required parts are never non-rule prose: the `> **Read this when:**` banner, the example, each rule's provenance, the document-level provenance line with any closing clause naming a hand edit, the `## Not determined` entries, and the rule block kept from the shipped skeleton.`` It is what keeps every grader, writer and hand editor exempting the same text as the conventions reviewer's check (18), which points at the entry for it (Task 4).

**Where this task stops.** This task adds the test file only. The test reads tree files as text, so it is a tree-reading test. Its `devscene.config.json` → `treeGuards` entries are added by **Task 7**, the catch-all task, because this `cli` task cannot reach that file. It edits no plugin file, and edits no existing test. `cli/test/direct-instruction-corpus.test.mjs` keeps its own assertions unchanged.

### Targets

- `cli/test/minimal-prose-corpus.test.mjs` (new)

**Work:**

- [ ] Open the file with the header this tree requires (`.claude/context/conventions.md` → `## The testing bar`, "A test file opens with the rule it exists to enforce"). In the form of `cli/test/direct-instruction-corpus.test.mjs`'s header, state:
  - the rule: every agent and command that writes or reviews a conventions document carries `layer-implementer`'s `## Minimal prose — every line carries a rule` section byte-identical; the non-rule-prose definition, the point-of-use sentence and the exemption literal are each one literal in that section, in `finding_grades.md` → `## Calibration` and in the shared conventions skeleton; and every grade line, check line and rule block stays in its section;
  - that it is registered as a tree guard in `devscene.config.json` → `treeGuards`, one entry per covered glob;
  - that it reads tracked files as read-only input and edits text in memory only;
  - what it deliberately does not cover: whether any document's prose meets the rule, which only a reviewer can judge.

  Use `node:test`, `node:assert/strict` and `WORKSPACE_ROOT` from `./helpers/fixture.mjs`, as that suite does.
- [ ] Section equality. Write a helper that returns the lines from `## Minimal prose — every line carries a rule` up to the next line starting `## `, or to the end of the file. Assert:
  - the heading occurs exactly once in each of `plugin/agents/layer-implementer.md`, `plugin/agents/conventions-writer.md`, `plugin/agents/conventions-reviewer.md` and `plugin/commands/analyze.md`;
  - each of the last three sections equals the implementer's, the failure message naming the file that differs;
  - the implementer's section contains the definition literal, the point-of-use sentence, the exemption literal and the `**The test — delete the line: who now reaches the wrong answer?**` label.
- [ ] Grade, check and rule-block lines, each asserted as one whole line under its heading. Reuse the section-scoped `checkGradeLine` pattern of `cli/test/direct-instruction-corpus.test.mjs`, copied locally, because that suite exports nothing:
  - the two `finding_grades.md` `## Calibration` rows, the first containing the definition literal, the point-of-use sentence and the exemption literal, and the `## Never a Must Fix on its own` line from Task 5;
  - the triggers row in each of the three reviewers, and their **Prose volume** line containing the conventions-document sentence and `which also names the text that is never such prose`;
  - in `conventions-reviewer.md`, the `18.` line containing the entry heading and the `C7.` line containing `check (18)`;
  - in `cli/templates/claude/context/conventions.md`, exactly one occurrence each of the definition literal, the point-of-use sentence, the exemption literal and `one a person or an agent makes by hand`, and the `**One harness rule, kept whatever else this document says**` line sitting after the `**What belongs here**` line and before the `**One generic example` line.
- [ ] Drift cases, each editing text **in memory** with a `replaceOnce` helper that fails when its edit no longer applies, as `direct-instruction-corpus.test.mjs` does, and asserting the exact failure message:
  1. one word changed inside `conventions-writer.md`'s copied section;
  2. the heading removed from `analyze.md`;
  3. the definition literal reworded in `finding_grades.md`'s row;
  4. `Must Fix` lowered to `Should Fix` in that row;
  5. the template block moved below the example;
  6. the `C7.` line dropped from `conventions-reviewer.md`;
  7. the exemption literal removed from `finding_grades.md`'s `## Calibration` row;
  8. the exemption literal reworded in the shared skeleton's block.
- [ ] Hold the shared strings in named constants at the top of the file: the heading, the definition literal, the point-of-use sentence, the exemption literal, the test label, each whole line asserted, the file paths. Write no line coordinate in any message.

**Verification:**

- `npm test --workspace cli -- test/minimal-prose-corpus.test.mjs`, run from the repository root as one plain foreground command, exits 0 with every case passing, the drift cases included. Read the `# pass` / `# fail` counts and the exit status.
- Each drift case fails for its own stated reason. A drift case whose edit no longer applies fails through `replaceOnce` and never reads as caught drift.

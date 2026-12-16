### Task 2 — Reword `layer-implementer`'s minimal-prose entry into the shared form that defines non-rule prose

**Goal:** Turn `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule` into the one wording that Task 3 copies into `conventions-writer` and `/devscene:analyze` and Task 4 copies into `conventions-reviewer`. The wording names **non-rule prose** as the violation in a conventions document, and holds nothing that binds only an implementer.

**Where this task stops.** This file is the **source** copy. Task 3 copies the section into `plugin/agents/conventions-writer.md` and `plugin/commands/analyze.md`, and Task 4 into `plugin/agents/conventions-reviewer.md`, each byte-for-byte. Task 6's test asserts that every copy equals this one, from the heading line up to the next `## ` heading. So after this task the section must hold only text that is true for all four readers. This task edits no other agent.

### Targets

- `plugin/agents/layer-implementer.md`

**Work:**

- [ ] Replace the body of `## Minimal prose — every line carries a rule`, from its heading up to `## Read first`, with exactly the text below. Write each paragraph as one line, with one blank line between paragraphs and one blank line before `## Read first`. Two paragraphs are unchanged from today: the first paragraph and the **The test** paragraph. **Code comments take the same test.** and the closing "This rule is stated here…" paragraph are also unchanged: keep them byte-identical to the current text.

  ```
  ## Minimal prose — every line carries a rule

  Binds text you write into a **durable** file — one read after the round that wrote it: this plugin's agent, command and instruction definitions, the adopter's auto-loaded root instruction file and conventions documents, the standing tracked artifacts under `<state_dir>` (`lessons.md`), and code comments. It never binds a round's **point-in-time** artifacts under `<state_dir>` — plans, reviews, findings, QA reports, statistics — where detail is the product and compressing one is a defect.

  **The test — delete the line: who now reaches the wrong answer?** Keep it if a reader you can name would do the wrong thing, or fail to do a required thing, without it; drop it if nobody would. "It explains why" is not an answer; name the reader. The test reads the text, not a file's layout, heading set or length: there is no word count, line budget, ratio or comment-density target, and none may be introduced.

  **Agent, command and instruction files take the stricter bar:** an agent, command or instruction file carries only what its reader must do, the facts it needs to do that, and every edge case. State each rule as a direct instruction, never the argument for it.

  **A conventions document carries no non-rule prose** — a sentence that is not itself a rule: the argument for a rule, narrative, a description of the current code, several citations for one fact, or a rule restated from the document that owns it. State each rule there as a direct instruction too. A conventions document may carry the one sentence a reader needs to apply the rule correctly at the point of use. The document contract's required parts are never non-rule prose: the `> **Read this when:**` banner, the example, each rule's provenance, the document-level provenance line with any closing clause naming a hand edit, the `## Not determined` entries, and the rule block kept from the shipped skeleton.

  **Rationale that must be recorded goes where nothing loads it** — a point-in-time artifact under `<state_dir>` (a unit's detail file, a review finding), a commit message, or the return or report you hand back. A standing artifact's entry carries only what a future run acts on: the one-line rule, the measured numbers and the class each divergence is filed under.

  <the current **Code comments take the same test.** paragraph, unchanged>

  <the current "This rule is stated here because it is harness doctrine…" paragraph, unchanged>
  ```

- [ ] The **A conventions document carries no non-rule prose** paragraph ends with the **exemption literal**, its last sentence above, byte-identical to the one Task 1 writes into the shared skeleton and Task 5 writes into `finding_grades.md` → `## Calibration`. It sits outside the definition literal, so the definition literal stays unchanged. It exempts exactly the parts `plugin/agents/conventions-writer.md` → `## The document` requires — the banner, the example, per-rule provenance, the document-level provenance line with its hand-edit clause, `## Not determined`, the kept rule block — and every copy Tasks 3 and 4 make carries it with the section. This entry is the one place the exemptions are stated for every reader of the entry; the conventions reviewer's check (18) points at it (Task 4).
- [ ] The sentence removed from the stricter-bar paragraph binds the implementer alone: *"Background in the detail file is not text to copy into the file; where the detail file asks for text this bar refuses, leave it out and record that under `**Deviations from plan:**`."* Move it unchanged to its own paragraph directly after the line `Adapt to the mode your prompt shows.` under `## Working modes`, so it still binds in every mode.
- [ ] Keep these exactly as they are. Other files and tests key on them:
  - the heading text `## Minimal prose — every line carries a rule`, cited by `### Match a sibling's schema, not its length` in this file;
  - the single line holding `agent, command or instruction file carries only what its reader must do, the facts it needs to do that, and every edge case` (`cli/test/direct-instruction-corpus.test.mjs` requires exactly one such line in this file);
  - every other section.

  Add no Must Fix grading phrase and no line coordinate.

**Verification:**

- `grep -c 'what its reader must do, the facts it needs to do that, and every edge case' plugin/agents/layer-implementer.md` prints `1`.
- `grep -c 'a sentence that is not itself a rule: the argument for a rule, narrative, a description of the current code, several citations for one fact, or a rule restated from the document that owns it' plugin/agents/layer-implementer.md` prints `1`.
- `grep -c 'required parts are never non-rule prose' plugin/agents/layer-implementer.md` prints `1`.
- `grep -n 'Background in the detail file' plugin/agents/layer-implementer.md` shows one hit, below `## Working modes`.
- No sentence inside the section names `**Deviations from plan:**` or tells the reader to do something only an implementer does.

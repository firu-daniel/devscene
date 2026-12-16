### Task 1 — Add the every-line-carries-a-rule block to the shared conventions skeleton `init` ships

**Goal:** Give the shared cross-layer skeleton that `devscene init` writes for a new adopter (`.claude/context/conventions.md` in the adopting repository) a rule block. The block binds every edit to any of that repository's conventions documents to the minimal-prose rule, whether the analyze command makes it or a person or a general-purpose agent makes it by hand.

**Where this task stops.** This task edits the template only. The conventions writer and reviewer contracts already keep the block between `**What belongs here**` and the example verbatim or restated (`plugin/agents/conventions-writer.md` → `## The document`, the "Keep the block between `**What belongs here**` and the generic example" bullet). Correcting their statement that the shared skeleton carries no such block is **Task 3's** (writer) and **Task 4's** (reviewer). **Task 6** adds the test that asserts this block. No conventions document of this repository is edited: `.claude/context/*.md` and `examples/notes-app/.claude/context/*.md` are out of scope.

### Targets

- `cli/templates/claude/context/conventions.md` — the shared cross-layer skeleton.

**Work:**

- [ ] Between the last bullet of the `**What belongs here**` list and the `**One generic example — the shape a rule takes here**` line, insert this block exactly. Keep one blank line before it, between its heading line and its bullet, and after it:

  ```
  **One harness rule, kept whatever else this document says**

  - **Every line carries a rule.** This binds every edit to any of this repository's conventions documents — one the harness's analyze command writes, and one a person or an agent makes by hand. Delete the line and ask who now reaches the wrong answer: keep it if a reader you can name would do the wrong thing, or fail to do a required thing, without it; drop it if nobody would. State each rule as a direct instruction, never the argument for it, and write no non-rule prose — a sentence that is not itself a rule: the argument for a rule, narrative, a description of the current code, several citations for one fact, or a rule restated from the document that owns it. A conventions document may carry the one sentence a reader needs to apply the rule correctly at the point of use. The document contract's required parts are never non-rule prose: the `> **Read this when:**` banner, the example, each rule's provenance, the document-level provenance line with any closing clause naming a hand edit, the `## Not determined` entries, and the rule block kept from the shipped skeleton.
  ```

  Two substrings of the bullet are wire literals that Tasks 2–6 carry or assert byte-for-byte, so type them exactly as above:
  - the **definition literal** `a sentence that is not itself a rule: the argument for a rule, narrative, a description of the current code, several citations for one fact, or a rule restated from the document that owns it`;
  - the **exemption literal**, the bullet's last sentence: ``The document contract's required parts are never non-rule prose: the `> **Read this when:**` banner, the example, each rule's provenance, the document-level provenance line with any closing clause naming a hand edit, the `## Not determined` entries, and the rule block kept from the shipped skeleton.`` It exempts the text the writer's contract requires (`plugin/agents/conventions-writer.md` → `## The document`: the banner, the example, per-rule provenance, the document-level provenance line and its hand-edit clause, `## Not determined`, the kept rule block), so a hand editor does not delete a required part as non-rule prose. The same sentence closes the entry Task 2 writes and the `finding_grades.md` row Task 5 writes.
- [ ] Keep everything else in the file unchanged: the `**What belongs here**` line appears exactly once, the footer stays, and `<!-- devscene:unfilled -->` stays the last line. Those two halves make up the untouched-skeleton test (`cli/src/generators/claudeContext.ts` → `UNFILLED_STUB_MARKER`, `SKELETON_GUIDANCE_MARKER`). The block carries no `{{…}}` token, because `claudeContext.ts` renders this template with `assertNoneSurvive` on. It also carries no `/devscene:` literal and no `${CLAUDE_PLUGIN_ROOT}` path.

**Verification:**

- `grep -c 'What belongs here' cli/templates/claude/context/conventions.md` prints `1`, and `tail -n 1` of the file is `<!-- devscene:unfilled -->`.
- `grep -n 'One harness rule\|One generic example' cli/templates/claude/context/conventions.md` shows the block's heading above the example's heading.
- `grep -c 'required parts are never non-rule prose' cli/templates/claude/context/conventions.md` prints `1`.
- `grep -c '{{' cli/templates/claude/context/conventions.md` prints the same count as `git show HEAD:cli/templates/claude/context/conventions.md | grep -c '{{'`.

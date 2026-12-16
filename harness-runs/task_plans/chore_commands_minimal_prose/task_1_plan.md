### Task 1 — Bring `analyze.md` to the minimal-prose bar

**Goal:** Cut every line of `plugin/commands/analyze.md` that no named reader needs: rationale, narrative, descriptions of other components, and rules restated from the file that owns them. Restate as a direct instruction any rule the file carries only through its argument. Every instruction, fact, edge case and quoted literal stays.

**The bar you apply.** Use `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`, its **stricter bar** for agent, command and instruction files: carry only what the reader must do, the facts it needs to do that, and every edge case. For each line, ask: if it were deleted, which named reader would reach the wrong answer? Keep the line only if you can name one. The reader here is the supervised `/devscene:analyze` session.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the session acts on stays, reworded or not.
- **Every literal another file quotes or cites stays byte-identical**: wire strings, return-field names, sentinel lines, every heading, and every step number and labelled sub-step another file cites.
- **This branch edits no test.** Make no cut that touches a phrase a test pins.
- **The per-cut check.** Before removing or rewording a sentence, run `git grep -nF -e '<a distinctive substring of it>' -- plugin cli docs scripts devscene-flow-host devscene-run-report graphscene README.md ARCHITECTURE.md` from the checkout root. A hit outside this file that quotes or cites the sentence means it stays. A hit that only shares the words in an unrelated sentence does not. Record each sentence the check made you keep under **Deviations from plan:**.
- A cut listed below that the per-cut check refuses stays in the file. A sentence not listed below that you judge fails the bar may be cut only after the same check, and is recorded under **Deviations from plan:**.

### Targets

- `plugin/commands/analyze.md`

**Pinned in this file — never edit these** (the cuts below avoid them):
- The whole `## Minimal prose — every line carries a rule` section, from its heading to the line before `## Steps`. `cli/test/minimal-prose-corpus.test.mjs` holds it byte-identical to three agent definitions.
- In (4a), the phrases `describing this pass only`, `at directory or area level` and `carrying no earlier pass forward`, all in the provenance-line paragraph. The file must not contain `skeleton-footer replacement` anywhere (`cli/test/conventions-provenance-line.test.mjs`).
- In (4b), four phrases: `the note replaces that section's previous note`, `bounded as (4a)'s provenance line is`, `whose per-section counterpart is the provenance note above` and `adds nothing to that section's provenance note`. (4b) must not contain any of the (4a) bound phrases.
- The lines opening `**(4a) The conventions documents**`, `**(4b) The \`project\` target` and `**(4c) The review`, which the test uses as slice markers, and the labels `(4c)`, `(4d)`, `(4d.0)`, `(4e)`. These are cited by `plugin/agents/conventions-reviewer.md`, `docs/analyze.md` and `docs/structured-agent-returns.md`.
- The literals `Reviewer finding not applied — ` and `Layer-writer divergence — `, every `conventions-writer.*` and `conventions-reviewer.*` field name, every dispatch-field name, and `<!-- devscene:unfilled -->` and the `<!-- devscene:setup-pending -->` pair.
- The prompt-line quotes in (4b), "writes this paragraph from the repository itself" and "fills this table from the repository's real file names".
- Step 5's citation `` (`cli/src/doctor/checks.ts` → `LAYER_PROFILE_CHECK`) `` and its sentence. `.claude/context/plugin.md` → `## Citation` cites it as its worked example.
- The `## Resolved values` rows for `<state_dir>`, `<scripts_dir>` and `<githooks_dir>`. The `<state_dir>` row matches `plugin/agents/conventions-writer.md`'s row word for word, and the other two follow from it.

**Work:**

- [ ] **`## Resolved values` and `## Context`.**
  - In the `<shared_conventions_path>` row, cut the clause `spelled out here because this body is Markdown and cannot import the CLI's \`SHARED_CONVENTIONS_PATH\` constant`. Also cut the closing clause `— the same derivation \`devscene init\` states when it resolves the analyze offer and \`doctor\` states in its \`setup-analysis\` check`. Keep the literal path, the `**This row is the only place in this file that path is spelled.**` sentence and the document-set derivation.
  - In `## Context`, cut the paragraph opening `The decisions this file applies, and what each was chosen over, are recorded in the harness repository's`. No reader of this file acts on it.
- [ ] **Steps 1–3.**
  - In step 1, keep the target order and cut its two `because …` clauses: `— the profile first, because every target after it is one of its rows, and \`sweep\` last, because its rows are derived from the finished conventions documents —`.
  - In step 1, cut the sentence `Every configuration this CLI generates carries a catch-all row pointing at \`<shared_conventions_path>\`, so that row is normally the \`conventions\` target under another name: one document, one write, per run.` Keep the skip rule bolded before it.
  - Reword `**Dispatch is keyed by document, not by target**, so the dedup rule above now holds by construction rather than by a walk: two targets naming one document produce one dispatch, and step 6 names the pair once.` to `**Dispatch is keyed by document, not by target**: two targets naming one document produce one dispatch, and step 6 names the pair once.`
  - In step 2's demand-set bullet, cut the sentence opening `Which definitions ask, and in what words, is re-derivable rather than listed here`, through its end at `rather than left to the derivation.` The list before it stays whole, the test-attribute convention included.
  - In step 3's opening paragraph, cut `because the \`action\` a write dispatch carries is decided by (4a), and a document (4a) classifies as \`skip\` must never have been dispatched`, ending the sentence at `write, review and fix alike`. Do not add a replacement: (4a) already says "A **skip** answer means **no dispatch at all**".
  - In step 3's argument block, cut `, which governs every layer and is normally the catch-all row's document, whose \`layers[].path\` is \`.\`` after "the **repository root** for the shared document".
- [ ] **Step 4, the opening paragraph through (4c).**
  - In step 4's opening paragraph, cut the two sentences from `Every write is **one whole document**, never a document` through `so a re-run asks about it.` The writer owns the whole-document write (`plugin/agents/conventions-writer.md`), and (4a) decides what a re-run asks.
  - In (4a)'s second paragraph, cut `— the one classification decided by the absence of a file rather than by its content`.
  - In (4a)'s third paragraph, cut the sentence opening `Nothing else moves — an untouched skeleton is still`. It restates the rules before it.
  - In the provenance paragraph, cut only the trailing `, graded by the reviewer's first check`. The pinned phrases stay.
  - In (4b), cut the sentence `**Named, never restated.**`. Cut the parenthetical `(an unforced \`devscene init\` re-run over a pre-existing file writes no banner, and an adopter may delete the block by hand)`. Cut the clause `, named here so this step and step 5 cannot be read as contradicting each other`, so the sentence reads "…with one exception: step 5's applied-proposal path re-renders the routing table to match the new layer list."
  - In (4c), end the sentence `This step **forwards** those three and never gathers them` at that word, cutting `: only the writer saw the pre-write file`. Cut the sentence opening `The corpus axis (4d) adds a **fixed** two iterations`, since (4d) states it. In the last paragraph, cut `; the \`layers\` proposal is reviewed by the person who says yes to it`.
- [ ] **(4d) and (4e).**
  - In (4d)'s opening paragraph, cut `: \`.claude/CLAUDE.md\` is a member, so a pass that ran before (4b) would grade a skeleton`.
  - Replace the whole paragraph opening `**The cap, in the receiving contract's own words**` with one direct sentence. It must keep the pointer and the one fact the session acts on: the shared cross-layer document, `role: fixable` like any document this run wrote, also takes the iteration fixes below. The cap itself is the writer's (`${CLAUDE_PLUGIN_ROOT}/agents/conventions-writer.md` → `## Invocation contract`).
  - In the `role: context` bullet, cut `, because a skip is the adopter's answer and a pass that overrode it would make \`skip\` mean "not yet"`. Cut the explanation after `**And \`.claude/CLAUDE.md\` when this session wrote neither section**`, that is, the dash clause through `nothing in it this run may fix.`
  - In the exclusion bullet, cut the sentence `A half-edited file carrying only the marker reaches this state, because (4a) asks about it and it can be answered \`skip\`.`
  - (4e) stays as it is.
- [ ] **Steps 5 and 6.**
  - In step 5, cut `; this file does not restate it` after the `## The document` pointer.
  - In step 6's first paragraph, cut `, so concurrency changes nothing a reader sees`.
  - In the `layers` bullet, cut `: a silent run must never leave a reader to infer that something was recorded`. The instruction to say so stays.
  - In the review-lines paragraph, cut `: the report is the run-time view, the document is the durable one`.
  - In the corpus block, cut `, that prefix being what names the finding's origin` after "printed intact where the declined item's `finding` carries one". Cut `, so a corpus that read fewer documents than this run classified is visible rather than inferred`.

**Verification:**

- `git diff HEAD -- plugin/commands/analyze.md` removes or changes no line that starts with `#`, no frontmatter line, and no line inside the `## Minimal prose — every line carries a rule` section.
- For each pinned literal listed above, `git grep -nF -e '<literal>' -- plugin/commands/analyze.md` still prints a match. `git grep -nF -e 'skeleton-footer replacement' -- plugin/commands/analyze.md` prints nothing.
- Every token in the `## Resolved values` table still appears in the body, and the lead-in's path placeholders `<target>` and `<json>` still resolve where it says, in `## Context` and step 5.
- Every behaviour has a surviving statement, checked against `git show HEAD:plugin/commands/analyze.md`: the target order, the skip of a row whose document was already covered, the `shared_document` values, the classification rules and their `--yes` defaults, the closed dispatch block, the corpus roles, the exclusion, both iterations and their skip rule, the verdict record, and the report order. Name in the return any cut that removed one.

**Deviations from plan:**
- Kept, per the per-cut check: step 2's demand-set sentence opening `Which definitions ask, and in what words, is re-derivable rather than listed here`. `docs/development.md` (Gate 8 pass criteria, the sentence ending `That is word for word how the command's own content contract was derived`) cites the command's `grep -rln "convention_symbols\|impl_stack"` derivation, so cutting it would leave that citation pointing at nothing.
- The pinned-literal re-grep printed no single-line match for `bounded as (4a)'s provenance line is` and `fills this table from the repository's real file names`: both are line-wrapped in the file at HEAD too (the provenance test collapses whitespace). Evidence they survive: `git diff HEAD -- plugin/commands/analyze.md` touches neither line.
- The `**The cap, in the receiving contract's own words**` paragraph is replaced by: "The shared cross-layer document is `role: fixable` like any other document this run wrote, so it also takes the iteration fixes below, within the cap `${CLAUDE_PLUGIN_ROOT}/agents/conventions-writer.md` → `## Invocation contract` states."
- `cli/test/conventions-provenance-line.test.mjs` pins phrases in this file but is not a test this unit wrote nor a selected tree guard, so it was not run. It is deferred to the Run gates phase. The cuts in (4a)–(4c) avoid every phrase it asserts.

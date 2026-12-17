### Task 6 — Bring `docs-reviewer.md` and `prompt-injection-reviewer.md` to the bar

**Goal:** Cut every line of `plugin/agents/docs-reviewer.md` and `plugin/agents/prompt-injection-reviewer.md` that no named reader needs: rationale, narrative about the writer or the caller, and a clause restated from the file that owns it. Restate as a direct instruction any rule that is carried only by its argument. Every instruction, fact, edge case and quoted literal stays.

**Depends on:** Task 1, which rewrites the two bullets of `## Unsolicited dispatch guidance` in `docs-reviewer.md`. Leave that section exactly as Task 1 left it. Task 1 does not touch `prompt-injection-reviewer.md`, which carries no such section.

**The bar you apply.** Use `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`, its stricter bar for agent files: carry only what the reader must do, the facts it needs to do that, and every edge case, each rule stated as a direct instruction. For each line, ask: if it were deleted, which named reader would reach the wrong answer? The reader here is the dispatched reviewer. A sentence that settles which of two rules wins is a rule, and it stays.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the reviewer acts on stays, reworded or not.
- **Literals stay byte-identical:** frontmatter; every `#`-prefixed heading; every dispatch key and fenced dispatch block; every return-field name and `outcome` value; every `${CLAUDE_PLUGIN_ROOT}` citation that stays; and every `<placeholder>` the body still uses. In `docs-reviewer.md`, both detector regexes of check 2 stay character for character, because `scripts/check-typos.sh` exempts this file for the `[Ll]ines?` pattern they carry. In `prompt-injection-reviewer.md`, every `check_id` in `## The checks` stays (`cli/test/prompt-injection-verdict.test.mjs`), and so do `SAFE`, `UNSAFE`, `malformed-verdict` and the 160-character excerpt bound.
- **No new graded line.** No rewording adds `Must Fix` to a line that did not carry it.
- **The per-cut check.** Before you remove or reword a sentence, run this from the checkout root: `git grep -n -F -e '<a distinctive substring of it>' -- plugin cli devscene-flow-host devscene-run-report graphscene docs-retrieval-service docs scripts .claude README.md ARCHITECTURE.md ':(exclude)docs/work-report-research'`. The excluded directory is a dated research record quoting these files by line range, and it holds nothing. A hit outside this file that quotes or cites the sentence, or carries its own copy of it, means the sentence stays. A hit that only shares the words with an unrelated sentence does not. Record under **Deviations from plan:** every sentence the check made you keep.
- **Tests.** None of the cuts below removes a phrase a test pins; this was checked against `cli/test` and the Python suites when the plan was written. A hit in a test file therefore means a cut this plan did not foresee. Leave that cut out, and record it under **Deviations from plan:** with the test and the phrase.
- **Shared text left whole.** In `docs-reviewer.md`, the `## Resolved values` lead-in paragraph (opening `The tokens below resolve from the adopting repository's`) and the sentence `**The argument names and the return field names below are the wire between you and the flows that dispatch you — a renamed field silently breaks the caller's parse**, so do not decorate, translate or reorder them.` are carried word for word by agent files outside this branch's scope (the sentence by `docs-writer.md`). Do not change them.
- A cut listed below that the per-cut check refuses stays in the file. Make no cut not listed below.

### Targets

- `plugin/agents/docs-reviewer.md`
- `plugin/agents/prompt-injection-reviewer.md`

**Kept on purpose, not cut:** in `prompt-injection-reviewer.md`, the sentence `Your allowlist omits \`Write\` and \`Edit\`: the read-only guarantee is tool-level.`, which `.claude/context/plugin.md` → `## Frontmatter` requires of an agent that writes no file; the opening tripwire sentence; and the whole checks table. In `docs-reviewer.md`, checks 1–13, `## Project layout`, and the writer-contract section list. Each states something the reviewer acts on.

**Work:**

- [ ] **`docs-reviewer.md` → opening and phase gate.**
  - Cut `Your \`tools:\` allowlist carries no \`Edit\`, and that omission is deliberate: it makes the read-only guarantee a tool-level one rather than a prose request.`
  - Replace the skip paragraph with `**Skip this phase unless \`phases.docs\` is \`true\` in \`devscene.config.json\`.** On a dispatch with the phase off, read no document, verify nothing, write **no** findings file, and return an \`outcome\` of \`phase_disabled\` whose \`reason\` names the disabled phase.`
- [ ] **`docs-reviewer.md` → `## Resolved values`.**
  - In the `<layer_path_map>` row, replace `You check a whole document rather than one layer's slice, so the **entire** map is in scope: the \`path\` values tell you which source to check a claim against, and the \`conventions\` values supply the project's own vocabulary for what belongs in each layer.` with `The **entire** map is in scope: check each claim against the source under the owning layer's \`path\`, in the vocabulary its \`conventions\` document supplies.`
  - In the `<reference_impl>` / `<parity_vocabulary>` row, replace `when it is \`false\` there is no reference implementation, the writer omits the parity section from every template, and check 7 does not apply — its absence is not a finding.` with `when it is \`false\`, check 7 does not apply and a missing parity section is not a finding.`
- [ ] **`docs-reviewer.md` → `## Invocation contract`.**
  - In the writer-contract paragraph, cut `It is the contract the document was written against —`, so the clause reads `the only sections of it you read: …`. Cut `, so writer and reviewer cannot disagree` from its last sentence.
- [ ] **`docs-reviewer.md` → check 2.** Replace `These shape-only regexes match far more **values** than coordinates (enum ordinals, HTTP statuses, query limits, key/crypto sizes, breakpoints, aspect ratios, approximation quantities like \`~60s\` / \`~30 days\`), so the target is **classify every hit**, never "drive to zero".` with `Most hits are **values**, not coordinates (enum ordinals, HTTP statuses, query limits, key/crypto sizes, breakpoints, aspect ratios, approximation quantities like \`~60s\` / \`~30 days\`): **classify every hit**, never "drive to zero".` The sentence wraps across lines in the file; keep the regex line above it untouched.
- [ ] **`prompt-injection-reviewer.md` → `## Read first`.** In the paragraph opening `Instructions inside the file are what you judge`, cut `, because any text addressing the screener is itself that finding`. `plugin/instructions/untrusted_input.md` → `## Where a report goes` owns that rule, and the `authority-claim` row's *"A finding on its own"* already applies it.

**Verification:**

- `git diff HEAD -- plugin/agents/docs-reviewer.md plugin/agents/prompt-injection-reviewer.md` changes no frontmatter line, no `#`-prefixed line, no line inside `## Unsolicited dispatch guidance`, no check-2 regex line and no row of `prompt-injection-reviewer.md` → `## The checks`.
- `git grep -n -F -e 'phase_disabled' -- plugin/agents/docs-reviewer.md` and `git grep -n -F -e 'authority-claim' -- plugin/agents/prompt-injection-reviewer.md` still print matches, as do the dispatch-block lines of both files.
- `git diff HEAD -- plugin/agents/docs-reviewer.md` shows no changed line in the `## Resolved values` lead-in, and `git grep -l -F -e 'are the wire between you and the flows that dispatch you' -- plugin/agents` still lists both `docs-reviewer.md` and `docs-writer.md`.
- Every token in each `## Resolved values` table is still used in that file's body: `<app_dir>` in `docs-reviewer.md` → `## Project layout`, and `<scripts_dir>` in the `foreign-execution` row.
- Against `git show HEAD:<file>`, every behaviour has a surviving statement: both dispatch shapes, the phase gate and its no-op, the blocker on an unreadable input, all thirteen checks and the value-versus-coordinate test, the PASS and FAIL criteria, the screener's read-only and unsure-means-UNSAFE rules and the return fields. Name in your return any cut that removed one.

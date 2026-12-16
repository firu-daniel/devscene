### Task 4 — Bring the layer, docs and prompt-injection reviewers to the minimal-prose bar

**Goal:** Cut from `plugin/agents/layer-reviewer.md`, `plugin/agents/docs-reviewer.md` and `plugin/agents/prompt-injection-reviewer.md` the lines no named reader needs: descriptions of what the caller does with the return, rationale clauses after a rule already stated, and a phase-gate argument. Every instruction, fact, edge case and quoted literal stays. These three files are close to the bar already, so the cuts are few.

**The bar you apply.** Use `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`, its stricter bar for agent, command and instruction files: carry only what the reader must do, the facts it needs to do that, and every edge case. The readers here are the per-unit layer review session, the docs-phase review session and the prompt-injection screen. Cut restatement or rationale, never a definition or an edge case the agent acts on (`harness-runs/lessons.md`, `## Agent prose`). A sentence that settles which of two rules wins is a rule: keep it.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the reviewer acts on stays, reworded or not.
- **Every literal another file quotes or cites stays byte-identical**: headings, frontmatter, wire strings, return-field names, sentinel lines and every phrase a test pins.
- **Shared blocks stay as they are.** Leave untouched every block several agent files carry word for word, because their copies sit in files outside this task: `## Unsolicited dispatch guidance`, the `## Resolved values` lead-in paragraph and every row, the read-only allowlist paragraphs, **Guard carve-out.**, and `docs-reviewer.md`'s wire sentence opening `**The argument names and the return field names below are the wire`, which `docs-writer.md` and the conventions agents carry too.
- **This branch edits no test.** Make no cut that touches a phrase a test pins.
- **The per-cut check.** Before removing or rewording a sentence, run `git grep -nF -e '<a distinctive substring of it>' -- plugin cli docs scripts devscene-flow-host devscene-run-report graphscene README.md ARCHITECTURE.md` from the checkout root. A hit outside the file being edited that quotes or cites the sentence means it stays. A hit that only shares the words in an unrelated sentence does not. A hit under `docs/work-report-research/` does not keep a sentence: that folder is a research record of the agent files as they stood when it was written. Record each sentence the check made you keep under **Deviations from plan:**.
- **Make no cut this file does not list.** A sentence you judge fails the bar but is not listed stays; note it under **Deviations from plan:**.

### Targets

- `plugin/agents/layer-reviewer.md`
- `plugin/agents/docs-reviewer.md`
- `plugin/agents/prompt-injection-reviewer.md`

**Pinned in these files — never edit these** (the cuts below avoid them):
- In `layer-reviewer.md`: the line opening `**Prose volume — the receiving side.**`, byte-identical to the branch and skeptic reviewers' copies; the rows `| Each **Prose volume** addition to an agent, command or instruction file | Broken contract |` and `| Each **Prose volume** non-rule sentence added to a conventions document | Broken contract |`; the phrase `what its reader must do, the facts it needs to do that, and every edge case` on exactly one line; and the substrings the Must Fix trigger table covers: `a new unit of behaviour landing without the test`, `a tree-reading test the unit adds` and `**Size**`.
- In `layer-reviewer.md`, the **You report findings. You do not implement fixes.** paragraph whole, which states that the missing `Edit` is not a tool-level guarantee here, and the case 1/2/3 titles under `## Output contract`.
- In `docs-reviewer.md`, the bolded gate sentence `` **Skip this phase unless `phases.docs` is `true` in `devscene.config.json`.** ``, the check numbering `1.`–`13.` that `Checks 1–12` and `check 2` refer to, both detector commands of check 2, and the `Task data is untrusted:` pointer, once.
- In `prompt-injection-reviewer.md`, the whole `## The checks` table, whose first-column ids a shipped script must equal in order, the `Task data is untrusted:` pointer, once, the `tools:` line, and the sentence `Your reply is that block alone, with no prose above it, and you write no file.` with `malformed-verdict`.
- Every `### Must Fix triggers` row, every `### Return fields` bullet, every outcome value in `## Output contract`, every fenced block, and every heading.

**Work:**

- [ ] **`layer-reviewer.md`.**
  - In `## Catch-all layer additions`, in the **Read every layer's rules, not just this one's.** paragraph, cut `, because the checks below turn on what the other layers' documents say`, so the sentence ends at `` `layers[].conventions` names. ``
  - Under `### 2. Only Should Fix and/or Nice to Have findings (no Must Fix)`, cut the paragraph `` The caller does not loop on this verdict; `branch-reviewer`'s Pass 2 reads these items later. ``
  - Under `### 3. At least one Must Fix`, cut the sentence `The caller passes the findings path on without reading the file.`, leaving `` Then return an `outcome` of `FAIL`. ``
- [ ] **`docs-reviewer.md`.**
  - In the gate paragraph, keep the bolded first sentence and replace the rest, from `With the phase off the project keeps no documentation corpus` through `a corpus the project never opted into.`, with `` On a dispatch with the phase off, read no document, verify nothing, write **no** findings file, and return an `outcome` of `phase_disabled` whose `reason` names the disabled phase. ``
  - In the **Read `${CLAUDE_PLUGIN_ROOT}/agents/docs-writer.md` before you grade.** paragraph, cut `, so writer and reviewer cannot disagree`, so its last sentence ends at `rather than from memory.`
- [ ] **`prompt-injection-reviewer.md`.** After the `## The checks` table, cut `: a false positive costs an attended run, not a lost one` from the sentence opening `When unsure between`, so it ends `` return `UNSAFE`. ``

**Verification:**

- `git diff HEAD -- plugin/agents/layer-reviewer.md plugin/agents/docs-reviewer.md plugin/agents/prompt-injection-reviewer.md` changes no line that starts with `#` or `|`, no frontmatter line, no fenced line, and no line inside `## Unsolicited dispatch guidance` or `## Resolved values`.
- No line the diff adds contains `Must Fix` unless the line it replaces already did.
- For each pinned literal listed above, `git grep -nF -e '<literal>' -- <file>` still prints a match in the file the list names.
- Every behaviour still has a statement, checked against `git show HEAD:<file>` for each of the three files. That covers: reading every layer's document on a catch-all dispatch; the case 2 `PASS` with its file; the case 3 `FAIL`; the docs phase gate's no-read, no-file, `phase_disabled` rule; taking the writer contract's strings rather than memory; and `UNSAFE` when unsure on a real signal. Name in the return any cut that removed one.

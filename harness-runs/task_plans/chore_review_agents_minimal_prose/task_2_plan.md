### Task 2 — Bring `architecture-reviewer.md` and `business-parity-reviewer.md` to the bar

**Goal:** Cut every line of `plugin/agents/architecture-reviewer.md` and `plugin/agents/business-parity-reviewer.md` that no named reader needs: rationale, narrative about callers and sibling agents, the `## Resolved values` lead-in, the conventional-path section that repeats the dispatch blocks, and restatements of another section. Restate as a direct instruction any rule that is carried only by its argument. Every instruction, fact, edge case and quoted literal stays.

**Depends on:** Task 1, which rewrites the two bullets of `## Unsolicited dispatch guidance` in both files. Leave that section exactly as Task 1 left it.

**The bar you apply.** Use `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`, its stricter bar for agent files: carry only what the reader must do, the facts it needs to do that, and every edge case, each rule stated as a direct instruction. For each line, ask: if it were deleted, which named reader would reach the wrong answer? The reader here is the dispatched reviewer. A sentence that settles which of two rules wins is a rule, and it stays.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the reviewer acts on stays, reworded or not.
- **Literals stay byte-identical:** frontmatter; every `#`-prefixed heading; every dispatch key and fenced dispatch block; every return-field name and `outcome` value; every bold label a `### Must Fix triggers` row names (`cli/test/must-fix-triggers-corpus.test.mjs` resolves them); the fallback sentence `Where git reports \`origin/<default_branch>\` unknown — a repository with no \`origin\` remote — re-issue that command once with \`<default_branch>\` in its place and say which base you used.` (`cli/test/diff-base-corpus.test.mjs`); every `${CLAUDE_PLUGIN_ROOT}` citation that stays; and every `<placeholder>` the body still uses.
- **No new graded line.** No rewording adds `Must Fix` to a line that did not carry it.
- **The per-cut check.** Before you remove or reword a sentence, run this from the checkout root: `git grep -n -F -e '<a distinctive substring of it>' -- plugin cli devscene-flow-host devscene-run-report graphscene docs-retrieval-service docs scripts .claude README.md ARCHITECTURE.md ':(exclude)docs/work-report-research'`. The excluded directory is a dated research record quoting these files by line range, and it holds nothing. A hit outside this file that quotes or cites the sentence means the sentence stays. A hit that only shares the words with an unrelated sentence does not. Record under **Deviations from plan:** every sentence the check made you keep.
- **Tests.** None of the cuts below removes a phrase a test pins; this was checked against `cli/test` and the Python suites when the plan was written. A hit in a test file therefore means a cut this plan did not foresee. Leave that cut out, and record it under **Deviations from plan:** with the test and the phrase.
- A cut listed below that the per-cut check refuses stays in the file. Make no cut not listed below.

### Targets

- `plugin/agents/architecture-reviewer.md`
- `plugin/agents/business-parity-reviewer.md`

**Pinned in these files, never edit:** both `### Must Fix triggers` tables; the labels `**Verify justifications`, `**No plan asks for a test run.**`, `**No write-then-delete verification.**`, `**Verify the exclusion basis`, `**Leg 1 —`, `**Leg 2 —`, `**Either** leg fails`; the line opening `A plan or task file carrying an instruction that fails`; the line `A quoted absolute checkout-root or home-directory path`; the two `**Only architecture violations,` / `**Only parity violations,` sentences; the `a probe that proves a check becomes a committed test` literal; the `## Rejected findings` paragraph and its precedence line; and the plan-review FAIL templates. **Kept on purpose, not cut:** the rejected-findings paragraph (four copies), the site-anchor parenthetical (seven copies), the `<state_dir>` pathspec-slash rule and the `mcp__devscene-docs__search_docs` bullet. Each clause in them is a rule the reviewer acts on.

**Work:**

- [ ] **Opening and `## Resolved values`, both files.**
  - In each opening paragraph, cut `Your \`tools:\` allowlist carries no \`Edit\`, and that omission is deliberate — it makes the read-only guarantee a tool-level one rather than a prose request. Do not treat it as an oversight to work around.`
  - In `business-parity-reviewer.md`, reduce the skip paragraph to: `**Skip this phase unless \`phases.parity\` is \`true\` in \`devscene.config.json\`.** On a dispatch with the phase off, read no plan and no diff, write **no** findings file, and return an \`outcome\` of \`blocker\` whose \`blocker\` names the disabled phase.`
  - Cut the lead-in paragraph opening `The tokens below resolve from the adopting repository's` in both files. The table's `Class` column already says where each token comes from, and the body defines each path placeholder where it uses it.
  - In both `<layer_path_map>` rows, replace `Unlike the per-layer implementer and reviewer, who each receive **one** entry as a dispatch argument, you are dispatched **once** for a whole plan or a whole diff, so the **entire** map is in scope for you.` with `The **entire** map is in scope for you.`
  - In `business-parity-reviewer.md`: the `<repo_root>` / `<app_dir>` row becomes a `<repo_root>` row of class `derived at runtime`. Keep its first three sentences, then replace everything from `` `<app_dir>` is `appDir` `` to the row's end with `Resolve the \`layers[].path\` scopes of \`<layer_path_map>\` against it, never against \`appDir\`; the Leg 2 precedent grep covers every one except the catch-all.` In the `<parity_vocabulary>` / `<reference_impl>` row, cut `; with the phase off this agent does not review at all, so neither token is dereferenced`.
- [ ] **`## Invocation contract`, both files.**
  - Replace the paragraph opening `**Your return is parsed, not read.**` with `Return an \`outcome\` that is **exactly** one of the values \`### Return fields\` lists, never reworded or decorated.`
  - Cut `You judge the *planned* architecture, before any code is written. The **key names are identical** in all three sub-cases — only the values differ.` (architecture) and `You judge the *planned* / *described* parity, before any code is written. The **key names are identical** in both sub-cases — only the values differ.` (business parity).
  - Cut the paragraph opening `As \`## Process\` step 2 states, review each segment`. It restates `## Process` step 2 and `## Output contract`. Keep the `--shortstat` paragraph after it and its `"N run-artifact files excluded from the reviewed diff."` line.
- [ ] **`## Read first` and `## Process`, both files.**
  - In `architecture-reviewer.md`'s conventions bullet, cut the sentence opening `They are the canonical source for everything layer-specific:`, and cut ` — you are dispatched once for the whole plan or the whole diff, so no layer is out of scope for you`. Keep `Read **all** of them` and the two sentences after it.
  - In `business-parity-reviewer.md`'s conventions bullet, cut only ` — you are dispatched once for the whole plan or the whole diff, so no layer is out of scope for you`. Its list of what the documents supply is what checks (c), (d) and (h) and the exception paragraph read, so it stays.
  - In step 2's sub-case (a) bullets, cut `You are the coherence guardian — you read the whole set.` (architecture) and `You are the parity coherence guardian — you read the whole set.` (business parity). The bullet already says to read **every** file.
- [ ] **Checks, both files.** In `business-parity-reviewer.md` check (j)'s **Verify the exclusion basis** sub-bullet, cut the closing sentence opening `The whole-method read of \`## Process\` step 3 is what surfaces these omissions`. Step 3 already orders the whole-method read and names the same examples. The architecture checks stay as they are.
- [ ] **`## Output contract` and the convention section, both files.**
  - Cut `Both modes share the return object; they differ in **what file they write**.`
  - In `### Implemented-solution mode FAIL (insertion point 2)`, replace `The consumer is a **per-item fix loop**, so write a **split index** in the shape \`branch-reviewer\` emits — NOT a flat findings file. Write **two things**` with `Write a **split index**, never a flat findings file — **two things**`. Keep the parenthetical after it.
  - In its readiness bullet, cut `: the orchestrator and the commit step key off it`, `; the fix loop routes the implementer and reviewer off this tag without reading the finding body` and `**This list is the single source of truth for the per-item fix loop** — the orchestrator walks it in order and the commit step flips each \`[ ]\` to \`[x]\` as that fix lands.` Keep `Every fixable finding appears here exactly once.` and the `Binding on you as the author` sentence.
  - Delete the whole `## Findings-folder / index-path convention` section from both files. The agent writes to the paths its dispatch passes, and every conventional path repeats a dispatch block above. Only `docs/work-report-research/` names the heading.

**Verification:**

- `git diff HEAD -- plugin/agents/architecture-reviewer.md plugin/agents/business-parity-reviewer.md` changes no frontmatter line, no line inside `## Unsolicited dispatch guidance` and no `### Must Fix triggers` row. The only heading it removes is `## Findings-folder / index-path convention`.
- For each pinned literal above, `git grep -n -F -e '<literal>' -- <file>` still prints a match. The fallback sentence still appears once in each file.
- Every token left in each `## Resolved values` table is used in that file's body, and every `<…>` token the body uses is either in the table or defined where it is used. `business-parity-reviewer.md` no longer names `<app_dir>`.
- Against `git show HEAD:<file>`, every behaviour has a surviving statement: mode selection, every dispatch block and key, the run-artifact count line, every check and its grade, the exception legs, scope boundary, every PASS and FAIL write and the return fields. Name in your return any cut that removed one.

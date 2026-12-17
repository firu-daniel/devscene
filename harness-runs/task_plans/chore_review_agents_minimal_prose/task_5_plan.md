### Task 5 — Bring `review-plan-reviewer.md` and `layer-reviewer.md` to the bar

**Goal:** Cut every line of `plugin/agents/review-plan-reviewer.md` and `plugin/agents/layer-reviewer.md` that no named reader needs: rationale, narrative about what the caller or the fix loop does with the return, conventional paths the dispatch already passes, and restatements of another section. Restate as a direct instruction any rule that is carried only by its argument. Every instruction, fact, edge case and quoted literal stays.

**Depends on:** Task 1, which rewrites the two bullets of `## Unsolicited dispatch guidance` in both files. Leave that section exactly as Task 1 left it.

**The bar you apply.** Use `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`, its stricter bar for agent files: carry only what the reader must do, the facts it needs to do that, and every edge case, each rule stated as a direct instruction. For each line, ask: if it were deleted, which named reader would reach the wrong answer? The reader here is the dispatched reviewer. A sentence that settles which of two rules wins is a rule, and it stays. `review-plan-reviewer.md`'s fixture sentence *"Where a check below and a fixture disagree, the fixture wins — **except where the fixture's own header note declares a deliberate deviation from the live form**"* is one, and so is the opening sentence of its `### Must Fix triggers` section.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the reviewer acts on stays, reworded or not.
- **Literals stay byte-identical:** frontmatter; every `#`-prefixed heading; every dispatch key and fenced dispatch block; every return-field name and `outcome` value; every bold label and heading a `### Must Fix triggers` row names (`cli/test/must-fix-triggers-corpus.test.mjs` resolves them); the fallback sentence `Where git reports \`origin/<default_branch>\` unknown — a repository with no \`origin\` remote — re-issue that command once with \`<default_branch>\` in its place and say which base you used.` (`cli/test/diff-base-corpus.test.mjs`); every `${CLAUDE_PLUGIN_ROOT}` citation that stays; and every `<placeholder>` the body still uses.
- **No new graded line.** No rewording adds `Must Fix` to a line that did not carry it.
- **The per-cut check.** Before you remove or reword a sentence, run this from the checkout root: `git grep -n -F -e '<a distinctive substring of it>' -- plugin cli devscene-flow-host devscene-run-report graphscene docs-retrieval-service docs scripts .claude README.md ARCHITECTURE.md ':(exclude)docs/work-report-research'`. The excluded directory is a dated research record quoting these files by line range, and it holds nothing. A hit outside this file that quotes or cites the sentence, or carries its own copy of it, means the sentence stays. A hit that only shares the words with an unrelated sentence does not. Record under **Deviations from plan:** every sentence the check made you keep.
- **Tests.** None of the cuts below removes a phrase a test pins; this was checked against `cli/test` and the Python suites when the plan was written. A hit in a test file therefore means a cut this plan did not foresee. Leave that cut out, and record it under **Deviations from plan:** with the test and the phrase.
- **Shared blocks left whole.** The `## Resolved values` lead-in paragraph (opening `The tokens below resolve from the adopting repository's`) in both files, and `review-plan-reviewer.md`'s `<repo_root>` / `<app_dir>` row, are carried word for word, or in their `<app_dir>` sentences, by agent files outside this branch's scope. Do not change them.
- A cut listed below that the per-cut check refuses stays in the file. Make no cut not listed below.

### Targets

- `plugin/agents/review-plan-reviewer.md`
- `plugin/agents/layer-reviewer.md`

**Pinned in these files, never edit:**
- Both `### Must Fix triggers` tables.
- `layer-reviewer.md`'s `**Prose volume — the receiving side.**` paragraph, byte-identical in three files (`cli/test/direct-instruction-corpus.test.mjs`, `cli/test/minimal-prose-corpus.test.mjs`).
- In `review-plan-reviewer.md`, the graded phrases `cli/test/must-fix-triggers-corpus.test.mjs` maps to rows: `one positioned after the findings sections`, `a finding file that only restates the title`, `A finding whose fix or sub-step asks for a test run`, `**Index ↔ finding correspondence (Must Fix):**`, `A pointer with no matching file`, `An orphan detail file`, `The round suffix on the index name`, and the exemption `Findings are grouped into **Must Fix**`.
- In `layer-reviewer.md`, the graded phrases `a new unit of behaviour landing without the test`, `a tree-reading test the unit adds` and `**Size**`.

**Kept on purpose, not cut:** the guard carve-out (five copies), the not-downgradable paragraph, the site-anchor parenthetical, `review-plan-reviewer.md` → `### Unactionable gates (Must Fix)` with its three boundaries and its calibration example, and `layer-reviewer.md` → `## Catch-all layer additions` apart from the clause below. Each clause in them is a rule the reviewer acts on.

**Work:**

- [ ] **Openings.**
  - In `review-plan-reviewer.md`, cut `Your \`tools:\` allowlist carries no \`Edit\`, and that omission is deliberate: it makes the read-only guarantee a tool-level one rather than a prose request. Do not treat it as an oversight to work around.` Keep the **One agent, two review families.** paragraph whole.
  - In `layer-reviewer.md`, cut `This is **a rule you keep, not a boundary the tool layer enforces**.`. The sentences before it already say `Write` and the probe route are no licence to fix anything.
- [ ] **`review-plan-reviewer.md` → `## Invocation contract`.**
  - In the `findings_folder` row, cut the sentence opening `Conventionally \`<state_dir>/review_plan_reviews/<branch>/\``.
  - Replace the paragraph opening `**Your return is parsed, not read.**` with `Return an \`outcome\` that is **exactly** one of the values \`### Return fields\` lists, never reworded or decorated. Every Must Fix names **which file** to change — the index or a specific \`finding_<N>.md\`.`
  - Cut the paragraph opening `The fix loop of \`${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md\``. The format checks below state what the fix loop needs.
- [ ] **`review-plan-reviewer.md` → `## Read first`, checks and `## Output contract`.**
  - In the conventions bullet, cut `, since the review is whole-branch: they state each layer's mandated identifiers (\`<convention_symbols>\`), boundaries and required accompanying sets, which is what makes a "missed check" judgeable`, so that it reads `Read **all** of them.` followed by the authority sentence. `<convention_symbols>` stays in use in `### Missed checks` and the parity spot-check.
  - In the **Index (`review_path`):** readiness bullet, cut ` — the orchestrator and the commit step key off it`.
  - In `### Reference-implementation parity spot-check (Must Fix)`, replace `The gate is scoped to **this section only**: with the phase off there is no reference implementation for a finding to cite, so nothing here applies, and *every structural, false-positive and missed-check test above is unaffected*.` with `The gate covers **this section only**; every structural, false-positive and missed-check test above still applies.` Cut `A hallucinated citation sends the fix loop to change correct code.`
  - In `## Output contract`, cut `On **both** verdicts below, an optional \`## Unsolicited dispatch guidance\` section may sit **above** the fenced block. It changes neither the block nor the saved file.` In the **Only Should Fix or Nice to Have** bullet, cut `They are a record and do not re-dispatch the review's author.`
- [ ] **`layer-reviewer.md` → invocation, catch-all and `## Output contract`.**
  - In the `iteration` row, cut `It is the next free index in \`findings_folder\`, which every layer of the unit shares.`. The row already says never to re-derive it.
  - In **Read every layer's rules, not just this one's.**, cut `, because the checks below turn on what the other layers' documents say`.
  - In `### 2. Only Should Fix and/or Nice to Have findings (no Must Fix)`, cut `The caller does not loop on this verdict; \`branch-reviewer\`'s Pass 2 reads these items later.` In `### 3. At least one Must Fix`, cut `The caller passes the findings path on without reading the file.` Cut `An optional \`## Unsolicited dispatch guidance\` section precedes your return object and changes nothing in it.`

**Verification:**

- `git diff HEAD -- plugin/agents/review-plan-reviewer.md plugin/agents/layer-reviewer.md` changes no frontmatter line, no `#`-prefixed line, no line inside `## Unsolicited dispatch guidance`, no `### Must Fix triggers` row and no pinned line listed above.
- For each pinned literal above, `git grep -n -F -e '<literal>' -- <file>` still prints a match. The fallback sentence still appears in `review-plan-reviewer.md`.
- `git diff HEAD -- <file>` shows no changed line in the `## Resolved values` lead-in of either file or in `review-plan-reviewer.md`'s `<repo_root>` / `<app_dir>` row.
- **Deviations from plan:**
  - Per-cut check kept `Your \`tools:\` allowlist carries no \`Edit\`, and that omission is deliberate: it makes the read-only guarantee a tool-level one rather than a prose request.` in `review-plan-reviewer.md` → the opening: `plugin/agents/docs-reviewer.md` carries its own copy of it. Only the following sentence, `Do not treat it as an oversight to work around.`, was cut (no hit outside this file).
  - Per-cut check kept ` — the orchestrator and the commit step key off it` in `review-plan-reviewer.md` → **Index (`review_path`):**: `plugin/samples/sample_task_plan.md` carries its own copy (`(the orchestrator and the commit step key off it)`).
- Against `git show HEAD:<file>`, every behaviour has a surviving statement: both dispatch blocks and the index-agnostic rule, the diff and layer mapping, every index, per-finding and correspondence check, the missed-check rule and its unfilled-table case, the unactionable-gate test, the three layer-reviewer output cases, the stop condition and the return fields. Name in your return any cut that removed one.

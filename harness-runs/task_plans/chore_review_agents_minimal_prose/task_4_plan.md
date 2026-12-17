### Task 4 — Bring `task-plan-reviewer.md` and `ui-tests-plan-reviewer.md` to the bar

**Goal:** Cut every line of `plugin/agents/task-plan-reviewer.md` and `plugin/agents/ui-tests-plan-reviewer.md` that no named reader needs: rationale, narrative about the caller's loop, a sample project's attribute names, and restatements of another section. Restate as a direct instruction any rule that is carried only by its argument. Every instruction, fact, edge case and quoted literal stays.

**Depends on:** Task 1, which rewrites the two bullets of `## Unsolicited dispatch guidance` in both files. Leave that section exactly as Task 1 left it.

**The bar you apply.** Use `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`, its stricter bar for agent files: carry only what the reader must do, the facts it needs to do that, and every edge case, each rule stated as a direct instruction. For each line, ask: if it were deleted, which named reader would reach the wrong answer? The reader here is the dispatched reviewer. A sentence that settles which of two rules wins is a rule, and it stays. `ui-tests-plan-reviewer.md`'s `Where the auto-loaded \`CLAUDE.md\` routing table names a document this definition does not, this definition wins.` is one.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the reviewer acts on stays, reworded or not.
- **Literals stay byte-identical:** frontmatter, whose `description:` carries *"the surface layer's test-attribute locator convention"*, quoted by `.claude/context/plugin.md`; every `#`-prefixed heading; every dispatch key and fenced dispatch block; every return-field name and `outcome` value; every bold label and heading a `### Must Fix triggers` row names (`cli/test/must-fix-triggers-corpus.test.mjs` resolves them); every `${CLAUDE_PLUGIN_ROOT}` citation that stays; and every `<placeholder>` the body still uses.
- **No new graded line.** No rewording adds `Must Fix` to a line that did not carry it.
- **The per-cut check.** Before you remove or reword a sentence, run this from the checkout root: `git grep -n -F -e '<a distinctive substring of it>' -- plugin cli devscene-flow-host devscene-run-report graphscene docs-retrieval-service docs scripts .claude README.md ARCHITECTURE.md ':(exclude)docs/work-report-research'`. The excluded directory is a dated research record quoting these files by line range, and it holds nothing. A hit outside this file that quotes or cites the sentence, or carries its own copy of it, means the sentence stays. A hit that only shares the words with an unrelated sentence does not. Record under **Deviations from plan:** every sentence the check made you keep.
- **Tests.** None of the cuts below removes a phrase a test pins; this was checked against `cli/test` and the Python suites when the plan was written. A hit in a test file therefore means a cut this plan did not foresee. Leave that cut out, and record it under **Deviations from plan:** with the test and the phrase.
- **Shared blocks left whole.** The `## Resolved values` lead-in paragraph (opening `The tokens below resolve from the adopting repository's`) in both files, and `task-plan-reviewer.md`'s `<repo_root>` / `<app_dir>` row, are carried word for word by agent files outside this branch's scope (the row by `task-plan-writer.md` and `ui-tests-plan-writer.md`). Do not change them.
- A cut listed below that the per-cut check refuses stays in the file. Make no cut not listed below.

### Targets

- `plugin/agents/task-plan-reviewer.md`
- `plugin/agents/ui-tests-plan-reviewer.md`

**Pinned in these files, never edit:**
- Both `### Must Fix triggers` tables, among them `| **No text without a reader** | Wrong build |` and `| **No write-then-delete verification** | Wrong build |`.
- The one line holding `what its reader must do, the facts it needs to do that, and every edge case` (`cli/test/direct-instruction-corpus.test.mjs`).
- `**No write-then-delete verification.**` and `a probe that proves a check becomes a committed test` (`cli/test/probe-becomes-test-corpus.test.mjs`).
- The **No task commits a workflow edit.** bullet (`cli/test/workflow-park-point-corpus.test.mjs`).
- The graded phrases `cli/test/must-fix-triggers-corpus.test.mjs` maps to rows. In task-plan-reviewer: `a plan that re-plans a ledger mistake`, `**Cross-task interfaces are restated on both sides**`, `**Tasks sequence bottom-up**`, `**Every unit the plan introduces carries its required accompanying set**`, `a missing requirement is a Must Fix`, `**Each omitted item is its own Must Fix**`, `A client-only gate is a Must Fix`, `An unconsumed path is a Must Fix`, `a silent infrastructure assumption is a Must Fix`, `The plan does not repeat a`, `asks for a test run the rule forbids`, `Only **Must Fix**`. In ui-tests-plan-reviewer: `A behaviour the branch adds with no covering test`. In both: the line opening `A plan or task file carrying an instruction that fails`.
- The untrusted-input pointer line in `## Read first` (`cli/test/untrusted-input-corpus.test.mjs`).

**Kept on purpose, not cut:** the rejected-findings paragraph and its precedence line, the guard carve-out, the not-downgradable paragraph, the `mcp__devscene-docs__search_docs` bullet, the Scope register duty, and every structure, correspondence, architecture, granularity, parity and completeness bullet. Each is a check the reviewer applies.

**Work:**

- [ ] **Openings.**
  - In `task-plan-reviewer.md`, cut `Your \`tools:\` allowlist carries no \`Edit\`, and that omission is deliberate: it makes the read-only guarantee a tool-level one rather than a prose request. Do not treat it as an oversight to work around.` In `ui-tests-plan-reviewer.md`, cut the same sentence, which there has no `Do not treat…` tail.
  - In `ui-tests-plan-reviewer.md`, replace the skip paragraph with `**Skip this phase unless \`phases.qa\` is \`true\` in \`devscene.config.json\`.** A dispatch with the phase off finds no index: return \`blocker\` by the **no-plan guard** at \`## Process\` step 0.`
- [ ] **`## Resolved values`.**
  - `task-plan-reviewer.md` `<layer_names>` row: replace `They are the permitted values of the readiness-entry layer tag on every entry you check, and the only values that route: the loop maps the tag to a dispatch one row per \`layers[]\` entry, and no other value routes.` with `They are the only permitted values of the readiness-entry layer tag.`
  - `ui-tests-plan-reviewer.md` `<layer_names>` row: replace `They are the only permitted values of the \`_(layer: …)_\` tag on a readiness entry, and the only values that route: the QA fix loop maps the tag to a dispatch one row per \`layers[]\` entry.` with `They are the only permitted values of the \`_(layer: …)_\` tag on a readiness entry.`
  - `ui-tests-plan-reviewer.md` `<layer_path_map>` row: cut the sentence opening `You need both halves:`. The two `## Read first` bullets on the surface layer's document and source directory state both uses.
- [ ] **`## Invocation contract`.**
  - `task-plan-reviewer.md`: replace the paragraph opening `**Your return is parsed, not read.**` with `Return an \`outcome\` that is **exactly** one of the values \`### Return fields\` lists, never reworded or decorated. Every Must Fix names **which file** to change — the story index or a specific \`task_<N>_plan.md\`.`
  - `ui-tests-plan-reviewer.md`: replace the paragraph opening `**Your return is parsed, not read.**` with `Return an \`outcome\` that is **exactly** one of the values \`### Return fields\` lists, never reworded or decorated. Every Must Fix names **which file** to change — the index or a specific \`ui_test_<N>.md\`.`
- [ ] **`ui-tests-plan-reviewer.md` → `## Read first`, `## Process` and checks.**
  - In the surface-layer conventions bullet, cut `(in the bundled sample project, \`data-qa-id\` / \`data-qa-value\` / \`data-qa-status\`)`. The bullet already names the three attribute families, and the values are one sample's.
  - In `## Process` step 2, cut `You are the coherence guardian — you read the whole set.` The step already says to read **every** per-test file.
  - Under `### Asserted attribute values agree with the source (Must Fix)`, cut `This group grades each asserted *value* against what the application writes.`, which restates the heading.

**Verification:**

- `git diff HEAD -- plugin/agents/task-plan-reviewer.md plugin/agents/ui-tests-plan-reviewer.md` changes no frontmatter line, no `#`-prefixed line, no line inside `## Unsolicited dispatch guidance`, no `### Must Fix triggers` row and no pinned line listed above.
- For each pinned literal above, `git grep -n -F -e '<literal>' -- <file>` still prints a match.
- `git diff HEAD -- <file>` shows no changed line in the `## Resolved values` lead-in of either file or in `task-plan-reviewer.md`'s `<repo_root>` / `<app_dir>` row; `git grep -l -F -e 'No step in this file uses `<app_dir>`.' -- plugin/agents` still lists `task-plan-reviewer.md`, `task-plan-writer.md` and `ui-tests-plan-writer.md`.
- Against `git show HEAD:<file>`, every behaviour has a surviving statement: the dispatch keys, the no-plan guard, both review modes and their converging variants, every structure and correspondence check, the attribute-value arms, the capability rules, the register duty, the round-file writes and the return fields. Name in your return any cut that removed one.

**Deviations from plan:**
- The per-cut check kept no listed sentence. Every hit outside the two target files was one of two kinds. (1) A byte-identical copy of the allowlist sentence in `docs-reviewer.md` and `review-plan-reviewer.md`; Tasks 5 and 6 cut those copies, as Task 3 → **Deviations from plan:** records. (2) A different sentence that only shares wording. These were the writers' own `<layer_names>` rows (`task-plan-writer.md`, `ui-tests-plan-writer.md`, `qa-tester.md`, `user-review-fix-plan-writer.md`), `ui-tests-plan-writer.md`'s own `You need both halves:` row, and `review-plan-reviewer.md`'s own `Your return is parsed, not read.` paragraph. No hit was in a test file.

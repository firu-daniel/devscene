### Task 7 — Bring `docs-writer.md` and `statistics-plan-writer.md` to the bar

**Goal:** Cut every line of `plugin/agents/docs-writer.md` and `plugin/agents/statistics-plan-writer.md` that no named reader needs: rationale, narrative about callers, and sentences that restate another section of the same file. Restate as a direct instruction any rule that is carried only by its argument. Every instruction, fact, edge case and quoted literal stays.

**Depends on:** Task 1, which rewrites the phase-off skip sentence and the dispatch-wire sentence of `docs-writer.md`. Leave those as Task 1 left them. Task 1 does not touch `statistics-plan-writer.md`.

**The bar you apply.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: an agent, command or instruction file carries only what its reader must do, the facts it needs to do that, and every edge case, each rule stated as a direct instruction, never the argument for it. For each line, ask: if it were deleted, which named reader would reach the wrong answer? The readers here are the dispatched docs writer, `docs-reviewer.md`, which reads six named sections of `docs-writer.md` as its contract, and the dispatched statistics writer. A sentence that settles which of two rules wins is a rule, and it stays. `Accuracy beats completeness beats prose.` is one.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case either agent acts on stays, reworded or not.
- **Literals stay byte-identical.** Frontmatter, every heading (the six `docs-writer.md` headings `docs-reviewer.md` names among them), every fenced block, every `### Return fields` line and every `outcome` value. Both templates. `⚠️ unverified` and `reachable? ❌`. The `anchor path moved` reason. The `untrusted_input.md` pointer in each file. In `statistics-plan-writer.md`: `record disposition of `, the four counting arms, the rubric weights, the formula, and the fallback sentence ``Where git reports `origin/<default_branch>` unknown — a repository with no `origin` remote — re-issue that command once with `<default_branch>` in its place and say which base you used.``, which another file's check reads. Every `${CLAUDE_PLUGIN_ROOT}` citation and `<placeholder>` that stays.
- **Never edit** either file's `## Resolved values` lead-in sentences that other agent files share (the first two sentences, opening `The tokens below resolve from the adopting repository's`), the `<repo_root>` / `<app_dir>` row of `docs-writer.md`, or the `Where the auto-loaded \`CLAUDE.md\` routing table names a document this definition does not, this definition wins.` line.
- **The per-cut check.** Before you remove or reword a sentence, run from the checkout root: `git grep -n -F -e '<a distinctive substring of it>' -- plugin cli docs scripts .claude README.md ARCHITECTURE.md devscene-flow-host devscene-run-report graphscene docs-retrieval-service`. Ignore hits under `docs/work-report-research/`, a dated research record. A hit outside this task's targets that quotes or cites the sentence means the sentence stays. A hit that carries its own copy of it means the cut is a shared-block change this plan did not foresee, so leave it out. A hit that shares only a fragment inside a different sentence does not count. `plugin/scripts/reserve-qa-user.sh`'s `does not self-heal` is one such fragment. Record under **Deviations from plan:** every cut the check made you leave out.
- **Tests.** No cut below removes a phrase a test pins; this was checked against `cli/test` and the Python suites. A hit in a test file means a cut this plan did not foresee: the phrase is not kept because a test pins it, and this layer cannot edit the test, so return an `outcome` of `blocker` naming the test file and the phrase.
- Make no cut that is not listed below.

### Targets

- `plugin/agents/docs-writer.md`
- `plugin/agents/statistics-plan-writer.md`

**Work:**

- [ ] **`docs-writer.md` → `## Resolved values`.**
  - In the `<docs_root>` row, cut `, which is the same gate that decides whether you run at all`.
  - In the `<layer_path_map>` row, replace `You research whole features rather than one layer's slice, so the **entire** map is in scope:` with `The **entire** map is in scope:`.
- [ ] **`docs-writer.md` → `## Invocation contract`, `### Survey` and `## Output contract`.**
  - Delete the whole line, just above the **A cited path you cannot read** paragraph, that names `docs-reviewer.md` and ends `is the consumer of every document you write; the two callers above read only your return object, never the document body.` `## Output contract`'s `Do not paste the document body.` already states the rule.
  - Replace ``**A rename / move / split / deletion is different: the `path` half of a symbol anchor does not self-heal.**`` with `**A rename / move / split / deletion is different.**`
  - Delete the line `Your final message IS your return value (not a human chat).`
- [ ] **`statistics-plan-writer.md` → opening and `## Resolved values`.**
  - Replace ``Nothing keys off your output: you write one file, with **no** `## Phase 2 Readiness` section and no per-finding files, and return a short return object.`` with ``Write one file, with **no** `## Phase 2 Readiness` section and no per-finding files, and return a short return object.``
  - Cut the lead-in's last sentence, `` No app-root token is declared, because none is used: this agent reads no application source — its two inputs and its one output are all run artifacts under `<state_dir>`.`` `## Read first` already names the only inputs.
- [ ] **`statistics-plan-writer.md` → `## Process`.**
  - Replace ``counted section-scoped so a `**Task K**` line elsewhere in the file cannot over-count:`` with `counted section-scoped:`.
  - In the **Minor** rubric bullet, cut ` Most observations land here.`
- [ ] **`statistics-plan-writer.md` → `## Output contract`.** Delete the line ``If the story index is missing (or any required input cannot be read), return `not_written` and write no file.`` `## Read first` and the `outcome` return field state the same rule.

**Verification:**

- `git diff HEAD -- plugin/agents/docs-writer.md plugin/agents/statistics-plan-writer.md` changes no frontmatter line, no heading, no line inside a fenced block, no `### Return fields` line, and neither sentence Task 1 rewrote.
- For each literal in **Literals stay byte-identical** above, `git grep -n -F -e '<literal>' -- <file>` still prints a match. The `origin/<default_branch>` fallback sentence still appears once in `statistics-plan-writer.md`.
- `git grep -n -F -e 'docs-writer.md' -- plugin/agents/docs-reviewer.md` still lists the six section headings, and each still resolves in `docs-writer.md`.
- Against `git show HEAD:<file>`, every behaviour has a surviving statement. For the docs writer: the three modes, the fix round, the hints-are-seeds rule, all six methodology steps, survey classification and the moved-path rule, write/update, both templates and every return field. For the statistics writer: both prompts, the denominator, the disposition clause, the fallback, the four arms, the rubric, the edge cases, the output sections and every return field. Name in your return any cut that removed one.

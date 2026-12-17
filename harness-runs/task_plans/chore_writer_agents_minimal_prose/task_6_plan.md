### Task 6 — Bring `user-review-fix-plan-writer.md` to the bar

**Goal:** Cut every line of `plugin/agents/user-review-fix-plan-writer.md` that no named reader needs: rationale and narrative about callers. Restate as a direct instruction any rule that is carried only by its argument. Every instruction, fact, edge case and quoted literal stays.

**Depends on:** Task 5, which makes the matching cut of `, because it usually documents or wires up what the other layers built` and of ` — it will not read it` in `ui-tests-plan-writer.md`. This task makes the same two cuts here, so the two files' parallel sentences keep reading alike.

**The bar you apply.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: an agent, command or instruction file carries only what its reader must do, the facts it needs to do that, and every edge case, each rule stated as a direct instruction, never the argument for it. For each line, ask: if it were deleted, which named reader would reach the wrong answer? The reader here is the dispatched user-review fix-plan writer. A sentence that settles which of two rules wins is a rule, and it stays.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the writer acts on stays, reworded or not.
- **Literals stay byte-identical:** frontmatter; every heading; the three fenced prompt blocks; every `### Return fields` line and every `outcome` value; every review-round shape literal (`## Review by @<login>`, `(The review carries no summary.)`, the `Requested changes on` / `Commented on` / `Approved` / `Reviewed … dismissed` state names, `## Inline comments`, the three `### \`<file>\`` heading forms, ``Made on commit `<sha>`.``, `By @<login>: <url>`, `#discussion_r`, `comments=`, ` **Review comments:** ` and `**Review comments:** <id>[, <id>…]`); `## Phase 2 Readiness — Ordered Fix List`; `## Out of scope / verified-OK`; `## Source observations`; both `untrusted_input.md` pointers (`→ \`## The rule\`` and `→ \`## The markers\``); the `<scripts_dir>/remote-run.sh` shape-owner citations; and every `${CLAUDE_PLUGIN_ROOT}` citation and `<placeholder>` that stays.
- **Kept on purpose, not cut:** `**This stays in the index** — the implement flow does NOT re-read the user-review file.` (`plugin/samples/sample_user_review_fix_plan.md` carries the same fact for the same section). Never edit the `## Resolved values` lead-in paragraph, the `<repo_root>` / `<app_dir>` row, the rejected-findings paragraph, the `Where the auto-loaded \`CLAUDE.md\` routing table names a document this definition does not, this definition wins.` line, or step 6's ledger-entry sentence.
- **The per-cut check.** Before you remove or reword a sentence, run from the checkout root: `git grep -n -F -e '<a distinctive substring of it>' -- plugin cli docs scripts .claude README.md ARCHITECTURE.md devscene-flow-host devscene-run-report graphscene docs-retrieval-service`. Ignore hits under `docs/work-report-research/`, a dated research record. A hit outside this file that quotes or cites the sentence means the sentence stays. A hit that carries its own copy of it means the cut is a shared-block change this plan did not foresee, so leave it out. A hit that shares only a fragment inside a different sentence does not count. Treat `ui-tests-plan-writer.md`, which Task 5 already cut, and `plugin/instructions/unit_loop_core.md`, a different sentence, as non-counting. Record under **Deviations from plan:** every cut the check made you leave out.
- **Tests.** No cut below removes a phrase a test pins; this was checked against `cli/test` and the Python suites. A hit in a test file means a cut this plan did not foresee: the phrase is not kept because a test pins it, and this layer cannot edit the test, so return an `outcome` of `blocker` naming the test file and the phrase.
- Make no cut that is not listed below.

### Targets

- `plugin/agents/user-review-fix-plan-writer.md`

**Work:**

- [ ] **`## Resolved values`.** In the `<scripts_dir>` row, replace ``This file names one of them, `remote-run.sh`, only as the producer of a pull-request review round (its `control` verb) and the owner of the review-comment line its `deliver` step reads; it never invokes it.`` with ``Never invoke `remote-run.sh`: this file names it only as the owner of the pull-request review shapes its `control` and `deliver` paragraphs state.``
- [ ] **`## Process` step 2.**
  - In the **File and line** bullet, cut ` — the user may cite a script, a config or any other file, so the citation is not scoped to the application's own tree`.
  - In the **Pull-request review comment** bullet, replace ``never by `<line>` alone, because this round's or a later round's fixes may have moved the code;`` with ``never by `<line>` alone;``.
- [ ] **`## Process` step 4.**
  - In the readiness bullet, cut `, so the orchestrator dispatches the right implementer/reviewer without reading the per-finding body`, and replace `last, because it usually documents or wires up what the other layers changed. Never re-sort` with `last. Never re-sort`.
  - In the `## Out of scope / verified-OK` bullet, cut `, so the user can confirm the writer's judgment`.
- [ ] **`## Process` step 6.** Replace `Typically 0–3 lines per review round — appending nothing is a normal outcome.` with `Appending nothing is a normal outcome.`
- [ ] **`## Output contract`.** Replace `Do not paste the fix plan content back to the orchestrator — it will not read it.` with `Do not paste the fix plan content back to the orchestrator.`

**Verification:**

- `git diff HEAD -- plugin/agents/user-review-fix-plan-writer.md` changes no frontmatter line, no heading, no line inside a fenced block and no `### Return fields` line.
- For each literal in **Literals stay byte-identical** above, `git grep -n -F -e '<literal>' -- plugin/agents/user-review-fix-plan-writer.md` still prints a match. `git grep -c -F -e 'untrusted_input.md' -- plugin/agents/user-review-fix-plan-writer.md` prints the same count as before the edit.
- `git grep -n -F -e 'last. Never re-sort' -- plugin/agents/user-review-fix-plan-writer.md plugin/agents/ui-tests-plan-writer.md` prints one line in each file.
- Against `git show HEAD:plugin/agents/user-review-fix-plan-writer.md`, every behaviour has a surviving statement: the three prompts, every reference type and how it resolves, the classification, every index section and per-finding field, the quality checks, the initial-write-only ledger append, the revision rules, and every return field. Name in your return any cut that removed one.

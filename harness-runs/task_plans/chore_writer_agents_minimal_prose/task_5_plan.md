### Task 5 — Bring `ui-tests-plan-writer.md` to the bar

**Goal:** Cut every line of `plugin/agents/ui-tests-plan-writer.md` that no named reader needs: rationale, narrative about the qa-tester and the callers, and maintainer notes. Restate as a direct instruction any rule that is carried only by its argument. Every instruction, fact, edge case and quoted literal stays.

**Depends on:** Task 1, which rewrites this file's phase-off skip sentence. Leave that paragraph as Task 1 left it.

**The bar you apply.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: an agent, command or instruction file carries only what its reader must do, the facts it needs to do that, and every edge case, each rule stated as a direct instruction, never the argument for it. For each line, ask: if it were deleted, which named reader would reach the wrong answer? The reader here is the dispatched UI-test plan writer. A sentence that settles which of two rules wins is a rule, and it stays.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the writer acts on stays, reworded or not.
- **Literals stay byte-identical:** frontmatter; every heading, `## Split output spec (mirror the \`task-plan-writer\` exactly)` included; the three fenced prompt blocks, which the callers quote; every `### Return fields` line and every `outcome` value; the capability strings `Playwright (interaction + network + console`, `chrome-devtools (performance / Core Web Vitals)` and `n/a (<qa_driver> variant declares no capability set)`; `## Phase 2 Readiness — Ordered Fix List`; the `${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md` → `## The rule` pointer; and every `${CLAUDE_PLUGIN_ROOT}` citation and `<placeholder>` that stays.
- **Kept on purpose, not cut:** the phrases `the layer's own test-attribute helper makes each one a grep` and `(the write loop converges *before* implementation, so it has no call site yet)`. Each tells the writer how to find an authority or that none exists yet, and `ui-tests-plan-reviewer.md` grades against the same rule. Never edit the `## Resolved values` lead-in paragraph, the `<repo_root>` / `<app_dir>` row, the rejected-findings paragraph, or the `Where the auto-loaded \`CLAUDE.md\` routing table names a document this definition does not, this definition wins.` line.
- **The per-cut check.** Before you remove or reword a sentence, run from the checkout root: `git grep -n -F -e '<a distinctive substring of it>' -- plugin cli docs scripts .claude README.md ARCHITECTURE.md devscene-flow-host devscene-run-report graphscene docs-retrieval-service`. Ignore hits under `docs/work-report-research/`, a dated research record. A hit outside this file that quotes or cites the sentence means the sentence stays. A hit that carries its own copy of it means the cut is a shared-block change this plan did not foresee, so leave it out. A hit that shares only a fragment inside a different sentence does not count. `plugin/instructions/unit_loop_core.md` carries `because it usually documents or wires up` inside a different sentence, so it does not count. Record under **Deviations from plan:** every cut the check made you leave out.
- **Tests.** No cut below removes a phrase a test pins; this was checked against `cli/test` and the Python suites. A hit in a test file means a cut this plan did not foresee: the phrase is not kept because a test pins it, and this layer cannot edit the test, so return an `outcome` of `blocker` naming the test file and the phrase.
- **The same edit in the sibling file.** `user-review-fix-plan-writer.md` (Task 6) makes the matching cut of `, because it usually documents or wires up what the other layers changed` and of ` — it will not read it`. This task makes the two cuts below in this file only.
- Make no cut that is not listed below.

### Targets

- `plugin/agents/ui-tests-plan-writer.md`

**Work:**

- [ ] **`## Resolved values`.** In the `<qa_creds_path>` row, replace `The qa-tester reads the live values at run time; your preconditions refer to the accounts, not to their credentials.` with `Your preconditions refer to the accounts, not to their credentials.`
- [ ] **`## Invocation contract`.**
  - Cut `This block is the single source of the augment prompt: both callers quote it verbatim.` Keep the placeholder-resolution sentences before it.
  - Cut ``Same shape as the `task-plan-writer`'s revision mode.``
  - Replace ``**The `no_ui` outcome is a routing signal, not an error** — the caller skips the reviewer and the whole QA loop on it, so never decorate or rename that value.`` with ``**Never decorate or rename the `no_ui` outcome value.**``
- [ ] **`## Read first`.**
  - In the surface-layer conventions bullet, replace ``— the document `init` generates at that layer's configured `layers[].conventions` path (conventionally under `.claude/context/`); take the pairing from `<layer_path_map>`.`` with ``— take the pairing from `<layer_path_map>`.``
  - Replace `**Your per-test files are outside the reach of any prose-minimisation rule**: a thinned expected value is a false failure that instructs the next agent to revert a correct change.` with `**Your per-test files are outside the reach of any prose-minimisation rule.**`
- [ ] **`## No-UI determination` and `### Capability guidance`.**
  - Replace `The **absence** of the index is the signal every QA consumer keys off; never write an empty index or a zero-entry readiness list.` with `Never write an empty index or a zero-entry readiness list.`
  - Cut ``The qa-tester cannot force one: request mocking (`browser_route`) is not reliably exposed and cannot intercept a long-lived streaming transport, network-condition / offline emulation is typically unavailable, and it is read-only on application code. `` Keep the bold rule before it and the not-testable sentence after it.
- [ ] **`### Test data`, `## Split output spec` and `## Output contract`.**
  - Replace `— these are the default tools, not edge cases.**` with `.**`, so the bold sentence reads `**Design around the single-session and sparse-seed limits before declaring a behaviour untestable.**`
  - In the readiness bullet, replace `last, because it usually documents or wires up what the other layers built. Never re-sort` with `last. Never re-sort`.
  - Replace `Do not paste the plan content back to the orchestrator — it will not read it.` with `Do not paste the plan content back to the orchestrator.`

**Verification:**

- `git diff HEAD -- plugin/agents/ui-tests-plan-writer.md` changes no frontmatter line, no heading, no line inside a fenced block, no `### Return fields` line, and not the skip paragraph Task 1 rewrote.
- For each literal in **Literals stay byte-identical** above, `git grep -n -F -e '<literal>' -- plugin/agents/ui-tests-plan-writer.md` still prints a match. Both kept phrases are still present.
- Against `git show HEAD:plugin/agents/ui-tests-plan-writer.md`, every behaviour has a surviving statement: the three prompts and their placeholders, augment and zero-change augment, revision and rejection recording, the no-UI stop and its return, the capability selection and its not-applicable marker, the no-backend-failure rule, the authority rule for expected literals, the test-data techniques and their question bound, both halves of the split output, the quality checks, and every return field. Name in your return any cut that removed one.

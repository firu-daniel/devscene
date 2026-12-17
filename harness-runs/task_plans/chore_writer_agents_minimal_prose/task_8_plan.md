### Task 8 — Bring `qa-tester.md` to the bar

**Goal:** Cut every line of `plugin/agents/qa-tester.md` that no named reader needs: rationale, narrative about the plugin and the caller, and pointers that add no action. Restate as a direct instruction any rule that is carried only by its argument. Every instruction, fact, edge case and quoted literal stays.

**Depends on:** Task 1, which rewrites this file's phase-off skip sentence and the location clause of its `## Read first` conventions bullet. Leave both as Task 1 left them.

**The bar you apply.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: an agent, command or instruction file carries only what its reader must do, the facts it needs to do that, and every edge case, each rule stated as a direct instruction, never the argument for it. For each line, ask: if it were deleted, which named reader would reach the wrong answer? The readers here are the dispatched interactive-test agent and `ui-tests-plan-writer.md`, which reads this file's frontmatter and its `## Which MCP to use (per-test selection rule — follow verbatim)` section. A sentence that settles which of two rules wins is a rule, and it stays.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact, edge case, tool call, exit-code branch and outcome rule stays, reworded or not.
- **Literals stay byte-identical:** frontmatter, the `tools:` line included; every heading, `## Which MCP to use (per-test selection rule — follow verbatim)` and the four `### 1.`–`### 4.` return headings included; the dispatch block and its keys; every `### Return fields` line and every `outcome` value; every tool name; the reserve/release script calls and their exit codes; the `Per-single-test invocation`, `Priority`, `Authentication`, `Running \`browser_evaluate\` safely`, `Asserting` and `Second browser for performance tests` labels other sections cite; the `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` citation and the profile-path sentences around it; the `untrusted_input.md`, `finding_grades.md` and `review_files.md` pointers; and every `${CLAUDE_PLUGIN_ROOT}` citation and `<placeholder>` that stays.
- **Kept on purpose, not cut:** the whole `## Unsolicited dispatch guidance` section, which ten agent files carry byte-identical; the `<app_root>` row's sentence `This is a **mode-contract binding** rather than a config value, and is deliberately a different name from the config token \`<app_dir>\` it is built from.`, which keeps the two tokens apart and which five instruction files share; and the `## Resolved values` lead-in paragraph.
- **The per-cut check.** Before you remove or reword a sentence, run from the checkout root: `git grep -n -F -e '<a distinctive substring of it>' -- plugin cli docs scripts .claude README.md ARCHITECTURE.md devscene-flow-host devscene-run-report graphscene docs-retrieval-service`. Ignore hits under `docs/work-report-research/`, a dated research record. A hit outside this file that quotes or cites the sentence means the sentence stays. A hit that carries its own copy of it means the cut is a shared-block change this plan did not foresee, so leave it out. A hit that shares only a fragment inside a different sentence does not count. Record under **Deviations from plan:** every cut the check made you leave out.
- **Tests.** No cut below removes a phrase a test pins; this was checked against `cli/test` and the Python suites. A hit in a test file means a cut this plan did not foresee: the phrase is not kept because a test pins it, and this layer cannot edit the test, so return an `outcome` of `blocker` naming the test file and the phrase.
- Make no cut that is not listed below.

### Targets

- `plugin/agents/qa-tester.md`

**Work:**

- [ ] **Opening.**
  - At the end of the **Driver gate** paragraph, cut `The two mobile variants point back at this file for the driver-neutral half of the operating contract; that pointer does not make this file runnable under their drivers.` Keep `so the \`blocker\` is the terminal outcome, not a routing hop.`
  - Replace ``**You are the only agent granted the browser-automation MCP tools**, by this file's `tools:` allowlist. Two browser MCP servers must be registered for this variant to work, and the project registers them itself; the plugin ships no server registration:`` with `Two browser MCP servers, which the project registers itself, serve this variant:`.
- [ ] **`## Invocation contract`.** In the `iteration` bullet, replace `— integer \`i\`, used in the findings filename, mirroring the layer-reviewer convention.` with `— integer \`i\`, used in the findings filename.`
- [ ] **`## Which MCP to use` and `## How it tests`, part one.**
  - Cut `, which Playwright MCP lacks` from the chrome-devtools bullet.
  - In **Running `browser_evaluate` safely**, replace `has **no timeout of its own** — an injected function whose promise never settles hangs the tool call **indefinitely** and wedges the entire run. So **never` with `has **no timeout of its own**, so an unsettled promise hangs the tool call **indefinitely**: **never`.
  - In **Mocking requests when a test needs it**, replace ``and only once you have confirmed the run grants it — an un-granted tool is **refused**: it is loaded but not allowed, so the run's permission mode decides it — and the generated unattended profile omits it for the adopter to add (`cli/templates/claude/settings.autonomous.qa.json` `_README`). Read the profile`` with `and only once you have confirmed the run grants it. Read the profile`. Leave every sentence from `Read the profile` onward unchanged.
  - In **Asserting**, replace `— nothing parses them, so never the primary assertion` with `— never the primary assertion`.
- [ ] **`## How it tests`, part two — Authentication.**
  - Replace ``Read the gitignored file at `<repo_root>/<qa_creds_path>` directly; the read is permission-friendly (no prompt).`` with ``Read the gitignored file at `<repo_root>/<qa_creds_path>` directly.``
  - Replace `**Park the account you drive (so parallel QA sessions never collide on one account).**` with `**Park the account you drive.**`
  - In the exit-code `2` bullet, cut ` (this means your rights→slot mapping was off)`.
- [ ] **`## Output contract`.**
  - In `### 2. Some tests fail`, cut `` — in the `branch-reviewer` split format`` (leading space included), so the sentence ends `plus one self-contained per-finding file.` and the `(Per-single-test mode: …)` parenthesis follows it unchanged.
  - In its readiness bullet, cut `, so the caller's fix loop routes the implementer and reviewer off the merged index without reading the QA finding body`.
  - In `### 4. The run cannot proceed`, cut `, so the caller halts rather than treating a blocked run as a pass`.

**Verification:**

- `git diff HEAD -- plugin/agents/qa-tester.md` changes no frontmatter line, no heading, no line of `## Unsolicited dispatch guidance`, no `### Return fields` line, no line inside a fenced block, and neither sentence Task 1 rewrote.
- For each literal in **Literals stay byte-identical** above, `git grep -n -F -e '<literal>' -- plugin/agents/qa-tester.md` still prints a match. `git grep -n -F -e 'qa-tester.md' -- plugin/agents/ui-tests-plan-writer.md plugin/agents/qa-tester-mobile-mcp.md plugin/agents/qa-tester-mobile-maestro.md` cites only headings and labels that still resolve.
- Against `git show HEAD:plugin/agents/qa-tester.md`, every behaviour has a surviving statement: the phase and driver gates, the namespace-unavailable blocker, the two boundaries, the preconditions and storage reset with its scope, both browsers' bootstrap sequences, the no-trace-without-navigation rule, element finding and its Should Fix, waiting, the evaluate time-box, the mocking grant check and its blocked cases, asserting and screenshots, the precondition-failure routing, authentication, account choice and parking with every exit code, the blocked-vs-finding rules, the per-single-test naming, the priority order, all four returns and every return field. Name in your return any cut that removed one.

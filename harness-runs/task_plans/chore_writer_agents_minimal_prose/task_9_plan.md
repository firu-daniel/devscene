### Task 9 — Bring `qa-tester-mobile-mcp.md` and `README.txt` to the bar

**Goal:** Cut the narrative and maintainer history in `plugin/agents/qa-tester-mobile-mcp.md` and `plugin/agents/README.txt` that no named reader needs. Every rule either file states, and every literal another file quotes or cites, stays.

**Depends on:** Task 1, which rewrites the phase-off skip sentence of both mobile variants. Leave it as Task 1 left it. `plugin/agents/qa-tester-mobile-maestro.md` takes no edit beyond Task 1's: its other lines are rules or sentences `ARCHITECTURE.md` quotes. Do not edit it here.

**The bar you apply.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: carry only what the reader must do, the facts it needs to do that, and every edge case, each rule stated as a direct instruction, never the argument for it. For each line, ask: if it were deleted, which named reader would reach the wrong answer? The readers are the dispatched `mobile-mcp` variant and whoever implements it later, and for `README.txt` the maintainer adding or changing an agent definition. A sentence that settles which of two rules wins is a rule, and it stays.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** The variant still stops with its `blocker` on every dispatch, and every directory rule in the README stays.
- **Literals stay byte-identical.** Frontmatter. Every heading, `## What this variant would drive` and `## Tool closure — why the allowlist is \`Read\` only today` included. The fenced not-implemented `blocker` line. Every `### Return fields` line. The sentence ``This file is a **declaration**: it reserves the dispatch name, fixes the tool closure, and records what this variant would drive and which contract it would follow.``, which `ARCHITECTURE.md` quotes. The paragraph opening `Stopping loudly is the point.`, which `ARCHITECTURE.md` quotes. Every `${CLAUDE_PLUGIN_ROOT}` citation. In `README.txt`: the section headings `The docs-retrieval grant — one roster, one wire` and `Sample fixture pointers — never rewrite one to make it resolve` with their underlines, which `.claude/context/plugin.md` cites; the eleven-file roster; both re-derivation commands; the `frontmatter: No frontmatter block found` message; and the measured `2.1.325 to 2.1.346` range.
- **The per-cut check.** Before you remove or reword a sentence, run from the checkout root: `git grep -n -F -e '<a distinctive substring of it>' -- plugin cli docs scripts .claude README.md ARCHITECTURE.md devscene-flow-host devscene-run-report graphscene docs-retrieval-service`. Ignore hits under `docs/work-report-research/`, a dated research record. A hit outside this task's targets that quotes or cites the sentence means the sentence stays. A hit that carries its own copy of it means the cut is a shared-block change this plan did not foresee, so leave it out. A hit that shares only a fragment inside a different sentence does not count. Record under **Deviations from plan:** every cut the check made you leave out.
- **Tests.** No cut below removes a phrase a test pins; this was checked against `cli/test` and the Python suites. A hit in a test file means a cut this plan did not foresee: the phrase is not kept because a test pins it, and this layer cannot edit the test, so return an `outcome` of `blocker` naming the test file and the phrase.
- Make no cut that is not listed below.

### Targets

- `plugin/agents/qa-tester-mobile-mcp.md`
- `plugin/agents/README.txt`

**Work:**

- [ ] **`qa-tester-mobile-mcp.md`.**
  - In the first `## What this variant would drive` bullet, cut ` The plugin ships no server registration, for this variant no more than for the implemented one.`
  - In `## Tool closure — why the allowlist is \`Read\` only today`, replace ``This file ships with a single built-in tool, `Read` — enough to resolve `<qa_driver>` from `devscene.config.json` — and the narrowing is deliberate: every dispatch stops at the not-implemented `blocker` above, so this variant writes no file and runs no shell command.`` with ``This file ships with a single built-in tool, `Read`, enough to resolve `<qa_driver>` from `devscene.config.json`.`` Keep the bold widening sentence and the second paragraph unchanged.
- [ ] **`README.txt`, opening paragraphs.**
  - In the first paragraph, cut `Roadmap item 4 filled it. ` and reflow the wrapped lines.
  - In the second paragraph, cut the sentence `So a non-\`web-playwright\` configuration stops loudly with a blocker instead of silently driving a browser at an application that is not there.` and reflow the wrapped lines. Keep the driver-gate sentence before it.
- [ ] **`README.txt`, `Sample fixture pointers` section.** Cut `Every one of those pointers resolves today. ` and reflow. Keep `Treat the pointer as the contract in both directions` and everything after it.
- [ ] **`README.txt`, `Port-time corrections` section.** Delete the whole section: the `Port-time corrections` heading, its underline and both paragraphs, through the end of the file. It records a past correction and states no rule a maintainer applies now. End the file on the last line of the `Sample fixture pointers` section with one trailing newline.

**Verification:**

- `git diff HEAD -- plugin/agents/qa-tester-mobile-mcp.md` changes no frontmatter line, no heading, no fenced line, no `### Return fields` line, and not the sentences Task 1 rewrote. The declaration sentence and the `Stopping loudly is the point.` paragraph are unchanged.
- `git grep -n -F -e 'Port-time corrections' -- plugin` prints nothing. Every README literal in **Literals stay byte-identical** above still prints a match with `git grep -n -F -e '<literal>' -- plugin/agents/README.txt`.
- `git grep -n -F -e 'README.txt' -- .claude CLAUDE.md docs plugin` cites only section headings and rules that still resolve in the file.
- Against `git show HEAD:plugin/agents/README.txt`, every directory rule survives: the one-dispatchable-name QA split and its driver gate, the allowlist rule and why no deny backstop is used, the `Glob` / `Grep` ceiling note, the `README.txt` naming reason, the docs-retrieval roster and its re-derivation, and the sample-pointer contract and report-don't-substitute rule. Name in your return any cut that removed one.

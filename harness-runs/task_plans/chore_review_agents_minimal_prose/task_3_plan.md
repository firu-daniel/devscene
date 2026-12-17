### Task 3 — Bring `branch-reviewer.md` and `skeptic-reviewer.md` to the bar

**Goal:** Cut every line of `plugin/agents/branch-reviewer.md` and `plugin/agents/skeptic-reviewer.md` that no named reader needs: rationale, narrative about callers and sibling agents, past-escape anecdotes the check text already states as a rule, and restatements of another section. Restate as a direct instruction any rule that is carried only by its argument. Every instruction, fact, edge case and quoted literal stays.

**Depends on:** Task 1, which rewrites the two bullets of `## Unsolicited dispatch guidance` in both files. Leave that section exactly as Task 1 left it.

**The bar you apply.** Use `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`, its stricter bar for agent files: carry only what the reader must do, the facts it needs to do that, and every edge case, each rule stated as a direct instruction. For each line, ask: if it were deleted, which named reader would reach the wrong answer? The reader here is the dispatched reviewer. A sentence that settles which of two rules wins is a rule, and it stays. `skeptic-reviewer.md` → `## What you are NOT` ends with one: *"That is a de-duplication rule over their filed findings, not a charter fence"* settles the de-duplication rule against checks 1, 3 and 4.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the reviewer acts on stays, reworded or not.
- **Literals stay byte-identical:** frontmatter; every `#`-prefixed heading; every dispatch key and fenced dispatch block; every return-field name and `outcome` value; every bold label a `### Must Fix triggers` row names (`cli/test/must-fix-triggers-corpus.test.mjs` resolves them); the fallback sentence `Where git reports \`origin/<default_branch>\` unknown — a repository with no \`origin\` remote — re-issue that command once with \`<default_branch>\` in its place and say which base you used.` (`cli/test/diff-base-corpus.test.mjs`); every `${CLAUDE_PLUGIN_ROOT}` citation that stays; and every `<placeholder>` the body still uses.
- **No new graded line.** No rewording adds `Must Fix` to a line that did not carry it.
- **The per-cut check.** Before you remove or reword a sentence, run this from the checkout root: `git grep -n -F -e '<a distinctive substring of it>' -- plugin cli devscene-flow-host devscene-run-report graphscene docs-retrieval-service docs scripts .claude README.md ARCHITECTURE.md ':(exclude)docs/work-report-research'`. The excluded directory is a dated research record quoting these files by line range, and it holds nothing. A hit outside this file that quotes or cites the sentence, or carries its own copy of it, means the sentence stays. A hit that only shares the words with an unrelated sentence does not. Record under **Deviations from plan:** every sentence the check made you keep.
- **Tests.** None of the cuts below removes a phrase a test pins; this was checked against `cli/test` and the Python suites when the plan was written. A hit in a test file therefore means a cut this plan did not foresee. Leave that cut out, and record it under **Deviations from plan:** with the test and the phrase.
- **Shared blocks left whole.** The `## Resolved values` lead-in paragraph (opening `The tokens below resolve from the adopting repository's`) and the `<repo_root>` / `<app_dir>` row are carried word for word, or in their `<app_dir>` sentences, by agent files outside this branch's scope. Do not change them.
- A cut listed below that the per-cut check refuses stays in the file. Make no cut not listed below.

### Targets

- `plugin/agents/branch-reviewer.md`
- `plugin/agents/skeptic-reviewer.md`

**Pinned in these files, never edit:**
- Both `### Must Fix triggers` tables.
- The `**Prose volume — the receiving side.**` paragraph, byte-identical in three files (`cli/test/direct-instruction-corpus.test.mjs`, `cli/test/minimal-prose-corpus.test.mjs`).
- The `<MAIN_REPO>` row (`cli/test/main-repo-resolution-corpus.test.mjs`).
- Both **Re-dispatch on a failed meta-review.** and **Re-dispatch with answers.** paragraphs and their fenced prompts (`cli/test/review-questions-park.test.mjs`, `devscene-flow-host/tests/test_review_literals.py`).
- The `Then grep \`<state_dir>/task_plans/<branch>/\` for every line opening \`**Assumption:** \`` sentence (`cli/test/assumption-line-corpus.test.mjs`).
- The `corpus_staleness` return-field bullets (`cli/test/agent-return-schemas.test.mjs`).
- The labels `**Cross-check business logic against`, `**Zero callers`, `**A divergence earns a call-out rather than a Must Fix`, `**never invoked from the path that should invoke it**`, `**Parity leg.**`, `**Security gating:**`, and the phrases `A fabricated citation (for example`, `Apply the two-leg test to every divergence`, `Prefer fewer, higher-confidence **Must Fix**`, `An item in this section with no explicit grade`.

**Kept on purpose, not cut:** the guard carve-out (five copies), the not-downgradable paragraph, the site-anchor parenthetical, **Checkbox discipline.**, the implementable-finding paragraph, the `<state_dir>` pathspec-slash rule, the `<docs_root>` and `mcp__devscene-docs__search_docs` bullets, and `skeptic-reviewer.md` → `## What you are NOT`. Each clause in them is a rule the reviewer acts on.

**Work:**

- [ ] **Openings.**
  - In both files, cut `Your \`tools:\` allowlist carries no \`Edit\`, and that omission is deliberate: it makes the read-only guarantee a tool-level one rather than a prose request. Do not treat it as an oversight to work around.`
  - In `branch-reviewer.md`, replace `Run every one of your own checks to the letter. \`skeptic-reviewer\` runs after you and repeats the caller check, the citation check and the two-leg divergence test from an adversarial posture; it is a backstop against a trusting pass, not a reason to defer a hard call.` with `Run every one of your own checks to the letter; never defer a hard call to \`skeptic-reviewer\`, which runs after you.`
  - In `skeptic-reviewer.md`, cut `, the **last automated review before QA**,` from the first sentence. Then replace everything from `You are a second pass over ground` through `**Your job is to distrust exactly those things.**` with `Treat the plan and, when \`phases.parity\` is \`true\`, \`<reference_impl>\` as claims to verify, never as the standard: that the reference is correct, that a cited "prompt point" or deferred-work marker exists and says what the code claims, and that new code is reachable.`
- [ ] **Invocation, `## Read first` and `## Process`.**
  - In `skeptic-reviewer.md`, cut the paragraph opening `**Your return is parsed, not read.**`. `## Output contract` already states which outcome a finding of each grade gives. Cut the paragraph opening `The per-item fix loop of`, since `## Findings format`'s closing line already requires the byte-compatible output.
  - In `branch-reviewer.md`'s conventions bullet, cut the sentence opening `They are the canonical source for everything project-specific this review turns on:`, and cut ` — you are dispatched once for the whole branch, so no layer is out of scope for you`. In `skeptic-reviewer.md`'s, cut `: you are dispatched once for the whole branch, so no layer is out of scope` and the sentence opening `They are where the mandated identifiers`. Keep its `Use them to state a finding in the project's own vocabulary` sentence.
  - In `branch-reviewer.md` Pass 1 step 5, replace `A missing behaviour is invisible in the project's own diff, so the spec side can never be reviewed from hunks, and a grep for one field will not reveal a whole *missing* branch` with `A grep for one field does not reveal a whole *missing* branch`, keeping the parenthetical list after it.
- [ ] **Checks.**
  - In `branch-reviewer.md` → **Parity with `<reference_impl>` (most impactful).**, replace `The gate is scoped to **this group only**: with the phase off there is no reference implementation to compare against, so nothing in this group applies, and *the rest of this agent's coverage is unchanged* — which is exactly what \`${CLAUDE_PLUGIN_ROOT}/instructions/code_review_instructions.md\` tells the caller to expect.` with `The gate covers **this group only**; every other check runs.`
  - In `skeptic-reviewer.md` check 2, replace `The gate is scoped to **that leg only**: with the phase off there is no reference implementation to copy a bug from, so the parity leg is inert, while the runtime-address leg below still runs and *checks 1 and 3–5 are entirely unaffected*.` with `The runtime-address leg and checks 1 and 3–5 always run.` In the **Parity leg.** bullet, replace the parenthetical opening `(Real escapes:` with `(for example, an external-call host built from the short spelling of \`<deploy_project_id>\` where the runtime host needs its fully-qualified form)`. That keeps the one use the `<deploy_project_id>` row names.
  - In `skeptic-reviewer.md`, cut the `(Real escape: …)` / `(Real escapes: …)` parentheticals closing check 1's first bullet, check 3's bullet and check 4's bullet. Each repeats an example the check's own sentence already gives.
  - In `skeptic-reviewer.md` → `## Confidence bar (limit false-positive churn)`, cut ` — your fixes are auto-applied downstream, so a false positive can introduce a regression` and `Finding count is not a measure of thoroughness, and the confidence bar above is what makes a clean return meaningful.`
- [ ] **Findings format and `## Output contract`.**
  - In both readiness bullets, cut the clause saying the orchestrator and the commit step key off the heading (`: the orchestrator and the commit step key off it` in branch, ` — the orchestrator and the commit step key off it` in skeptic). Cut the fix-loop routing clause too: `; the fix loop routes the implementer and reviewer off this tag without opening the finding body` in branch, ` — so the fix loop routes the implementer and reviewer off this tag without opening the finding body` in skeptic.
  - In `branch-reviewer.md` → `## Findings format`, replace `Keep that filename shape: the round-suffix logic depends on it (a re-review becomes` with `Keep that filename shape (a re-review becomes`.
  - Cut `An optional \`## Unsolicited dispatch guidance\` section sits above the fenced block and changes nothing in it.` (branch) and `An optional \`## Unsolicited dispatch guidance\` section sits **above** the fenced block and changes neither the block nor any file.` (skeptic). That section's own bullets state its placement.

**Verification:**

- `git diff HEAD -- plugin/agents/branch-reviewer.md plugin/agents/skeptic-reviewer.md` changes no frontmatter line, no `#`-prefixed line, no line inside `## Unsolicited dispatch guidance`, no `### Must Fix triggers` row and no pinned line listed above.
- For each pinned literal above, `git grep -n -F -e '<literal>' -- <file>` still prints a match. The fallback sentence still appears in each file.
- `git diff HEAD -- <file>` shows no changed line in the `## Resolved values` lead-in or the `<repo_root>` / `<app_dir>` row of either file. `<deploy_project_id>` is still used in check 2.
- Against `git show HEAD:<file>`, every behaviour has a surviving statement: both modes and Pass 2, both re-dispatches, the sweep's exit handling, the caller check, the two-leg test, the de-duplication rule and its carve-out for checks 1, 3 and 4, the confidence bar, every write and the return fields. Name in your return any cut that removed one.

**Deviations from plan:**
- The per-cut check kept no sentence. Outside-file hits that were judged and did not block a cut:
  - The allowlist sentence has byte-identical copies in `docs-reviewer.md`, `review-plan-reviewer.md`, `task-plan-reviewer.md` and `ui-tests-plan-reviewer.md`. Tasks 2, 4, 5 and 6 cut every copy, so removing it here leaves no copy behind on the branch. `.claude/context/plugin.md` → `## Frontmatter` quotes `conventions-reviewer.md`'s own wording, which this task does not touch.
  - These hits are independent sentences that only share wording, not copies or quotes of the cut text: `last automated review before QA` (`plan_orchestration_instructions_core.md` → `## Phase C2`); `The gate is scoped to` and `the orchestrator and the commit step key off it` (`review-plan-reviewer.md`); `Your return is parsed, not read.` (each reviewer's own paragraph, with different content); `round-suffix logic depends on it` (`plugin/samples/`).
- **Assumption:** In skeptic check 2's **Parity leg.**, the replacement parenthetical comes straight after the earlier `(… claiming parity)` and ends with a full stop, because the old `(Real escapes: …)` was its own sentence. This is punctuation only and can be reverted.

### Task 1 — Bring the branch and skeptic reviewers to the minimal-prose bar

**Goal:** Cut from `plugin/agents/branch-reviewer.md` and `plugin/agents/skeptic-reviewer.md` the lines no named reader needs: narrative about another reviewer, rationale for a rule stated beside it, and "Real escape" anecdotes that repeat the rule they sit in. Restate a rule carried only by its argument as a direct instruction. Every instruction, fact, edge case and quoted literal stays.

**The bar you apply.** Use `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`, its stricter bar for agent, command and instruction files: carry only what the reader must do, the facts it needs to do that, and every edge case. The readers here are the end-of-branch `branch-reviewer` and `skeptic-reviewer` sessions. Cut restatement or rationale, never a definition or an edge case the agent acts on (`harness-runs/lessons.md`, `## Agent prose`). A sentence that settles which of two rules wins is a rule: keep it.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the reviewer acts on stays, reworded or not.
- **Every literal another file quotes or cites stays byte-identical**: headings, frontmatter, wire strings, return-field names, sentinel lines and every phrase a test pins.
- **Shared blocks stay as they are.** Leave untouched every block several agent files carry word for word, because their copies sit in files outside this task: `## Unsolicited dispatch guidance`, the `## Resolved values` lead-in paragraph and the shared rows (`<repo_root>` / `<app_dir>`, `<state_dir>`, `<docs_root>`, `<docs_retrieval>`, `<parity_vocabulary>` / `<reference_impl>`, `<convention_symbols>`, `<impl_stack>`), the read-only allowlist paragraph, the docs-tool bullet, the incidental-findings bullet, the site-anchor parenthetical, **Every finding must be implementable as written**, **Checkbox discipline.**, **Guard carve-out.**, the Leg 2 precedent grep, and the no-remote fallback sentence.
- **This branch edits no test.** Make no cut that touches a phrase a test pins.
- **The per-cut check.** Before removing or rewording a sentence, run `git grep -nF -e '<a distinctive substring of it>' -- plugin cli docs scripts devscene-flow-host devscene-run-report graphscene README.md ARCHITECTURE.md` from the checkout root. A hit outside the file being edited that quotes or cites the sentence means it stays. A hit that only shares the words in an unrelated sentence does not. A hit under `docs/work-report-research/` does not keep a sentence: that folder is a research record of the agent files as they stood when it was written. Record each sentence the check made you keep under **Deviations from plan:**.
- **Make no cut this file does not list.** A sentence you judge fails the bar but is not listed stays; note it under **Deviations from plan:**.

### Targets

- `plugin/agents/branch-reviewer.md`
- `plugin/agents/skeptic-reviewer.md`

**Pinned in these files — never edit these** (the cuts below avoid them):
- In both files, the line opening `**Prose volume — the receiving side.**`, whole and byte-identical between the two, with the `### Must Fix triggers` rows `| Each **Prose volume** addition to an agent, command or instruction file | Broken contract |` and `| Each **Prose volume** non-rule sentence added to a conventions document | Broken contract |`.
- The phrase `what its reader must do, the facts it needs to do that, and every edge case`: it occurs on exactly one line of each file, and no edit may add a second.
- In both files, `## Process` step 2's sentence from `` Then grep `<state_dir>/task_plans/<branch>/` for every line opening `**Assumption:** ` `` to the end of its line, byte-identical between the two.
- In both files, the whole `**Re-dispatch with answers.**` paragraph and its fenced answer form ending ` Park answer: <question_file> + <answer_file>.`, the `live answer` line rule and the `Park answer consumed: ` marker, all inside `## Invocation contract`.
- In both files, the line opening `When this branch's work falsifies a rule a conventions document states`, and the two `corpus_staleness` type sub-bullets under `### Return fields`.
- In both files, the sentence `` Where git reports `origin/<default_branch>` unknown — a repository with no `origin` remote — re-issue that command once with `<default_branch>` in its place and say which base you used. ``
- In `branch-reviewer.md`, the substrings the Must Fix trigger table covers: `**Cross-check business logic against`, `**Zero callers`, `A required accompanying test missing or skipped (`, `A tree-reading test the branch adds`, `A file over the first size threshold`, `An item in this section with no explicit grade`, `**A divergence earns a call-out rather than a Must Fix`. Also the `<MAIN_REPO>` row and `### Pass 0 — the deterministic sweep`, which other files cite.
- In `skeptic-reviewer.md`, the substrings `**never invoked from the path that should invoke it**`, `**Parity leg.**`, `A fabricated citation (for example`, `Apply the two-leg test to every divergence`, `**Security gating:**` and `Prefer fewer, higher-confidence **Must Fix**`. Also the `` git diff origin/<default_branch>...HEAD --stat `` line of `## Process` step 1, and the `## What you are NOT` sentence opening *"That is a de-duplication rule over their filed findings, not a charter fence"*, which settles de-duplication against the shared checks.
- Every `### Must Fix triggers` row, every `### Return fields` bullet, every outcome value in `## Output contract`, and every heading.

**Work:**

- [ ] **`branch-reviewer.md`, the opening.** Replace the paragraph `` Run every one of your own checks to the letter. `skeptic-reviewer` runs after you and repeats the caller check, the citation check and the two-leg divergence test from an adversarial posture; it is a backstop against a trusting pass, not a reason to defer a hard call. `` with `` Run every one of your own checks to the letter, and never defer one to `skeptic-reviewer`, which runs after you. ``
- [ ] **`branch-reviewer.md`, `## Common findings to look for (high-yield checks)`.** In the **Parity with `<reference_impl>` (most impactful).** paragraph, replace `with the phase off there is no reference implementation to compare against, so nothing in this group applies, and *the rest of this agent's coverage is unchanged* — which is exactly what `${CLAUDE_PLUGIN_ROOT}/instructions/code_review_instructions.md` tells the caller to expect.` with `with the phase off nothing in this group applies, and *the rest of this agent's coverage is unchanged*.` The bolded gate sentence before it and the sentence opening `When the phase is on,` after it stay.
- [ ] **`skeptic-reviewer.md`, the opening paragraph.** Replace the three sentences from `You are a second pass over ground the earlier reviewers already cover` through `You grade both as claims:` with `` Grade the plan and, when `phases.parity` is `true`, `<reference_impl>` as claims, never as standards: ``. The text after the colon stays as it is, from `that the reference is correct` through `**Your job is to distrust exactly those things.**`. The opening sentence, `You are the **Skeptic Reviewer**, the **last automated review before QA**, …`, stays. `## Adversarial checks (your high-yield scope)` already states that checks 1, 3 and 4 are `branch-reviewer`'s too.
- [ ] **`skeptic-reviewer.md`, `## Adversarial checks (your high-yield scope)`.** Cut three anecdotes, each with its leading space, because each repeats the rule of the bullet it closes:
  - In check 1: ` (Real escape: an encrypt-before-upload write path was defined but never wired into the upload call, so media shipped as plaintext.)`
  - In check 3: ` (Real escapes: a deep-link auto-open dropped behind a non-existent "point 6"; an own-message insert citing a reference line that in fact routes differently.)`
  - In check 4: the closing parenthetical opening ` (Real escape: a like/dislike toggle`, through its closing `)`.
  - Check 2's `(Real escapes: …)` parenthetical stays: it carries the short-versus-fully-qualified host case the `<deploy_project_id>` row points at.
- [ ] **`skeptic-reviewer.md`, `## Confidence bar (limit false-positive churn)`.**
  - Replace `**Only emit a finding you have proven from the code** — your fixes are auto-applied downstream, so a false positive can introduce a regression.` with `**Only emit a finding you have proven from the code.**`. The rest of that paragraph stays, from `Prefer fewer, higher-confidence` on.
  - Cut the sentence `Finding count is not a measure of thoroughness, and the confidence bar above is what makes a clean return meaningful.` The bolded sentence before it stays.

**Verification:**

- `git diff HEAD -- plugin/agents/branch-reviewer.md plugin/agents/skeptic-reviewer.md` changes no line that starts with `#` or `|`, no frontmatter line, and no line inside `## Unsolicited dispatch guidance`, `## Resolved values`, `### Return fields` or a fenced block.
- No line the diff adds contains `Must Fix` unless the line it replaces already did. No line the diff adds contains `what its reader must do, the facts it needs to do that, and every edge case`.
- For each pinned literal listed above, `git grep -nF -e '<literal>' -- plugin/agents/branch-reviewer.md plugin/agents/skeptic-reviewer.md` still prints a match in the file the list names.
- Every behaviour still has a statement, checked against `git show HEAD:plugin/agents/branch-reviewer.md` and `git show HEAD:plugin/agents/skeptic-reviewer.md`. That covers: never deferring a check to the skeptic pass; the parity group's scope; the claims the skeptic distrusts; checks 1–5 with their grades; the confidence bar; and a clean `PASS` being correct. Name in the return any cut that removed one.

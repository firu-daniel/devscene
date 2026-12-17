### Task 3 — Bring `conventions-reviewer.md` to the bar

**Goal:** Cut every line of `plugin/agents/conventions-reviewer.md` that no named reader needs: rationale, narrative about the run, and restatements of another section. Restate as a direct instruction any rule that is carried only by its argument. Every instruction, fact, edge case, check and quoted literal stays.

**Depends on:** Task 1, which rewrites six sentences of this file: the `<scripts_dir>` row's probe clause, the dispatch-wire sentence, the stop condition's opening, check (3)'s build-output clause, false positive (b)'s first sentence and the `Take the strings from it` sentence. Leave those as Task 1 left them.

**The bar you apply.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: an agent, command or instruction file carries only what its reader must do, the facts it needs to do that, and every edge case, each rule stated as a direct instruction, never the argument for it. For each line, ask: if it were deleted, which named reader would reach the wrong answer? The reader here is the dispatched conventions reviewer. A sentence that settles which of two rules wins is a rule, and it stays. Examples here: `That carve-out is **not** (8)'s value-vs-coordinate test, which keeps a census.`, the C2 overlap sentence, the disjointness exceptions, and `**Checks (9), (10) and (18), and `C6` and `C7`, are not that.**`

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every check, exemption, correction and edge case stays, reworded or not.
- **Literals stay byte-identical:** frontmatter; every heading; every check number and its bold label; every dispatch key and value table; every `### Return fields` line; every `outcome` value; the line opening `17. **The workflow-edit rule is where it is owed.**` with the writer's bullet label on it; the line opening `18. **Every line carries a rule.**`; the line opening `C7. **Non-rule prose across the set**` with `check (18)` on it; check (1)'s provenance-line clause, with `describing this pass only` and `at directory or area level`; the `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` literal; `Reviewer finding not applied — `; `Field names byte-stable.`; the sentence `Your \`tools:\` allowlist carries no \`Write\` and no \`Edit\`, and that omission is deliberate: it makes the read-only guarantee tool-level rather than a prose request.`, which `.claude/context/plugin.md` quotes; check (14)'s five token classes, which `docs/development.md` mirrors; and every `${CLAUDE_PLUGIN_ROOT}` citation and `<placeholder>` that stays.
- **Never edit** `## Minimal prose — every line carries a rule` (byte-identical in four files by decision), the `## Resolved values` lead-in paragraph, the `<app_dir>` row, or the `Where the auto-loaded \`CLAUDE.md\` routing table names a document this definition does not, this definition wins.` line.
- **The per-cut check.** Before you remove or reword a sentence, run from the checkout root: `git grep -n -F -e '<a distinctive substring of it>' -- plugin cli docs scripts .claude README.md ARCHITECTURE.md devscene-flow-host devscene-run-report graphscene docs-retrieval-service`. Ignore hits under `docs/work-report-research/`, a dated research record. A hit outside this file that quotes or cites the sentence means the sentence stays. A hit that carries its own copy of it means the cut is a shared-block change this plan did not foresee, so leave it out. A hit that shares only a fragment inside a different sentence does not count. Record under **Deviations from plan:** every cut the check made you leave out.
- **Tests.** No cut below removes a phrase a test pins; this was checked against `cli/test` and the Python suites. A hit in a test file means a cut this plan did not foresee: the phrase is not kept because a test pins it, and this layer cannot edit the test, so return an `outcome` of `blocker` naming the test file and the phrase.
- Make no cut that is not listed below.

### Targets

- `plugin/agents/conventions-reviewer.md`

**Work:**

- [ ] **Opening and `## Invocation contract`.**
  - Replace the paragraph `**What you establish, and what you do not.** You move the line: a rule the code contradicts, a rule with no attributable source, a lost contract, a coordinate, a template placeholder left standing. You do not move it all the way — a rule the code can neither corroborate nor contradict, correctly attributed, passes you as written.` with `A rule the code can neither corroborate nor contradict, correctly attributed, passes as written.`
  - Replace ``**On `pass: document`, the three `prior_*` values are the only record of the pre-write document that reaches you.** There is nothing for you to re-read: checks (1) and (2) compare against these **supplied strings**, never against a file you open.`` with ``**On `pass: document`, checks (1) and (2) compare against the three `prior_*` values as supplied strings, never against a file you open.**``
  - In the `target`-inside-`corpus_documents` paragraph, cut `` (`docs/analyze.md`, `## 1. The target vocabulary`)`` and ``, because its evidence is the session's repo-wide `project`-target survey rather than any one layer's path``.
  - In the paragraph opening ``**The three `prior_*` values are not sent on a corpus dispatch**``, cut ` — on this axis every member is in view, so the anchor is the set itself`, so its last sentence ends at `is likewise not sent.`
- [ ] **`## What to verify`, checks (1)–(15).**
  - Replace `Accuracy first. Each check names its own exemptions` with `Each check names its own exemptions`.
  - In check (8), replace `— it is a durable artifact, so the anchor is a symbol` with `— the anchor is a symbol`.
  - In check (9)'s first sub-bullet, replace ``**And a census inside `## Not determined` is a finding on its own**, that section recording what the code cannot settle rather than what it settles today.`` with ``**And a census inside `## Not determined` is a finding on its own.**``
  - In check (14), cut `, and an audit command built on one reports a clean result while matching nothing`, and replace `Path-shaped is a lexical test and the subject of this check is not, so **five token classes` with `**Five token classes`. Leave the five classes and their wording as they are.
  - In check (15), replace ``A rule requiring a write under `.claude/**` is the finding: the tool layer refuses those paths ahead of any permission entry, so it parks a run. So is`` with ``A rule requiring a write under `.claude/**` is the finding. So is``.
- [ ] **`## The corpus pass — what to verify`.**
  - Cut `, so no corpus-check finding can be read as a document-pass check` from its opening paragraph.
  - Cut `, and raising it here is the second pass repeating the first` from the **Disjointness** paragraph.
  - In false positive (b), cut `, reused rather than a new one` and keep the pointer to the writer's reconciliation rule. In (c), cut `` — the same exclusion `shared_document`'s `none` states on the document axis``.
  - Replace ``**A coherent corpus omits `findings`, and that is a complete answer, not an under-delivery.**`` with ``**A coherent corpus omits `findings`.**``
  - Replace `There is no third pass to defer to, and no verdict to emit on either iteration.` with `There is no third pass to defer to.`
- [ ] **`## What you do not do`.** Cut `An implementer is graded against whatever this document states, so an invented intent or a census is a factual defect.` Keep the bold sentence before it. In the paragraph opening `**No severity band and no verdict field, on either axis.**`, cut `Their absence is the contract, not an omission; `, so the bold sentence is followed directly by the clause that names what `outcome` carries: the axis reviewed, never a judgement.
- [ ] **`## Output contract`.**
  - Replace `That object is your return value; you write no file, on either axis. Field names byte-stable.` with `Field names byte-stable.`
  - Replace `A finding you cannot state as a concrete correction is one the writer cannot act on, and no later dispatch of yours restates it for you.` with `Raise no finding you cannot state as a concrete correction.`

**Verification:**

- `git diff HEAD -- plugin/agents/conventions-reviewer.md` changes no frontmatter line, no heading, no check number or check label, no `### Return fields` line, no line of `## Minimal prose — every line carries a rule`, and none of the sentences Task 1 rewrote.
- For each literal in **Literals stay byte-identical** above, `git grep -n -F -e '<literal>' -- plugin/agents/conventions-reviewer.md` still prints a match. Exactly one line still opens with each of `17. **The workflow-edit rule is where it is owed.**`, `18. **Every line carries a rule.**` and `C7. **Non-rule prose across the set**`.
- Against `git show HEAD:plugin/agents/conventions-reviewer.md`, every behaviour has a surviving statement: both dispatch tables and their stop conditions and dispatch counts, every check (1)–(18) with its exemptions and concrete correction, the sweep-target run list, C1–C7, the disjointness rule and its three exceptions, the `target: project` check set, the three false positives, the iteration-2 narrowing, the no-nitpick rule, and every return field. Name in your return any cut that removed one.

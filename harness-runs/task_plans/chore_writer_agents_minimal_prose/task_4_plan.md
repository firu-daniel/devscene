### Task 4 — Bring `task-plan-writer.md` and `layer-implementer.md` to the bar

**Goal:** Cut the few lines of `plugin/agents/task-plan-writer.md` and `plugin/agents/layer-implementer.md` that no named reader needs, and restate as a direct instruction any rule carried only by its argument. Both files are already close to the bar; the cuts below are the whole of this task. Every instruction, fact, edge case and quoted literal stays.

**Depends on:** Task 1, which rewrites the `## Read first` conventions-document bullet of `task-plan-writer.md`. Leave that bullet as Task 1 left it.

**The bar you apply.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: an agent, command or instruction file carries only what its reader must do, the facts it needs to do that, and every edge case, each rule stated as a direct instruction, never the argument for it. For each line, ask: if it were deleted, which named reader would reach the wrong answer? The readers here are the dispatched task-plan writer and the dispatched layer implementer. A sentence that settles which of two rules wins is a rule, and it stays.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case either agent acts on stays, reworded or not.
- **Literals stay byte-identical.** Frontmatter, every heading, every `### Return fields` line and every `outcome` value. Every bold label another file cites: in `task-plan-writer.md`, `**Workflow edits:**`, `**Conventions-document prohibition**` (with its `Under \`.claude/\`` sentence, which `conventions-writer.md` cites), `**Scope closure:**` and `**story-level background only.**`; in `layer-implementer.md`, `**A workflow park point, in every mode.**`, `**Ask or assume.**`, `**Assumption:** `, `**A sandbox refusal is the boundary working, in every mode.**`, `**Standing-prohibition disposition.**`, `**What this route does not change.**` and `**Readiness-index licence`. The literals `### Workflow change (applied by hand)` (in both `## Process` and `## Revision mode` of the writer), `workflow park point: `, `a probe that proves a check becomes a committed test`, and the one line of each file holding `what its reader must do, the facts it needs to do that, and every edge case`. Every `${CLAUDE_PLUGIN_ROOT}` citation and `<placeholder>` that stays.
- **Never edit** `## Minimal prose — every line carries a rule` in `layer-implementer.md` (byte-identical in four files by decision), either file's `## Resolved values` lead-in paragraph, the `<repo_root>` / `<app_dir>` row of `task-plan-writer.md`, or the rejected-findings paragraph.
- **The per-cut check.** Before you remove or reword a sentence, run from the checkout root: `git grep -n -F -e '<a distinctive substring of it>' -- plugin cli docs scripts .claude README.md ARCHITECTURE.md devscene-flow-host devscene-run-report graphscene docs-retrieval-service`. Ignore hits under `docs/work-report-research/`, a dated research record. A hit outside this task's targets that quotes or cites the sentence means the sentence stays. A hit that carries its own copy of it means the cut is a shared-block change this plan did not foresee, so leave it out. A hit that shares only a fragment inside a different sentence does not count. Record under **Deviations from plan:** every cut the check made you leave out.
- **Tests.** No cut below removes a phrase a test pins; this was checked against `cli/test` and the Python suites. A hit in a test file means a cut this plan did not foresee: the phrase is not kept because a test pins it, and this layer cannot edit the test, so return an `outcome` of `blocker` naming the test file and the phrase.
- Make no cut that is not listed below.

### Targets

- `plugin/agents/task-plan-writer.md`
- `plugin/agents/layer-implementer.md`

**Work:**

- [ ] **`task-plan-writer.md`.**
  - In the `**Conventions-document prohibition:**` bullet, cut ``A conventions document is the run's standard, never its work: `/devscene:analyze` and a human change it. ``. Keep the `Under \`.claude/\`` sentence after it, and the **What you do instead.** sub-bullet, which names the route.
  - In step 7, replace ``Author all tasks together so task naming, `**Depends on:**` links and shared citations stay coherent across files.`` with ``Author all tasks together, keeping task naming, `**Depends on:**` links and shared citations coherent across files.``
  - In `## Output contract`, replace `Do not paste the plan content back to the orchestrator — it will not read it.` with `Do not paste the plan content back to the orchestrator.`
- [ ] **`layer-implementer.md` → `## Scope`.** Replace ``This rule is harness doctrine and is stated here in full rather than cited; where the adopter's own rules document restates it (the file `layers[].conventions` names), nothing here depends on that restatement.`` with ``This rule binds whether or not the adopter's conventions document (the file `layers[].conventions` names) restates it.``
- [ ] **`layer-implementer.md` → `## Working modes` and `## Output contract`.**
  - At the end of the **Readiness-index licence** paragraph, cut ``The test: did you change a `[ ]` / `[x]` marker inside a `## Phase 2 Readiness — Ordered Fix List`, or edit any other line of that section in an index a run is iterating, when no dispatched task assigned you that file? That is a contract violation regardless of the reason.`` The rule and its carve-out, stated earlier in that paragraph, stay.
  - In item 3 of the report list, replace `— **replace with your project's list** when you write that document:` with `— for example:`.

**Verification:**

- `git diff HEAD -- plugin/agents/task-plan-writer.md plugin/agents/layer-implementer.md` changes no frontmatter line, no heading, no `### Return fields` line, no line of `## Minimal prose — every line carries a rule`, and not the `## Read first` bullet Task 1 rewrote.
- For each literal in **Literals stay byte-identical** above, `git grep -n -F -e '<literal>' -- <file>` still prints a match. `git grep -c -F -e 'what its reader must do, the facts it needs to do that, and every edge case' -- plugin/agents/task-plan-writer.md plugin/agents/layer-implementer.md` still prints `1` for each file.
- `git grep -n -F -e '**Conventions-document prohibition**' -- plugin/agents/conventions-writer.md` still finds its citation, and the cited bullet in `task-plan-writer.md` still states that a step writing under `.claude/**` parks a run.
- Against `git show HEAD:<file>`, every behaviour has a surviving statement: the readiness-marker licence and its carve-out, the line-coordinate rule and its point-in-time exception, the report's evidence item, and the conventions-document prohibition with its split and its `corpus_staleness` route. Name in your return any cut that removed one.

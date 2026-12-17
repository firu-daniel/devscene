### Task 1 — Rewrite the five shared blocks in every file that carries a copy

**Goal:** Cut the non-rule text from the blocks that several agent files carry as their own copies, and make the same edit in every copy so the copies still read alike. Every instruction in each block stays.

**Where this task stops.** This task edits only the sentences named below. The other edits to `conventions-writer.md`, `conventions-reviewer.md`, `task-plan-writer.md`, `ui-tests-plan-writer.md`, `docs-writer.md`, `qa-tester.md` and `qa-tester-mobile-mcp.md` belong to Tasks 2–9, which run after this one and leave these sentences as this task leaves them. In the eight reviewer files (`architecture-reviewer.md`, `branch-reviewer.md`, `business-parity-reviewer.md`, `review-plan-reviewer.md`, `skeptic-reviewer.md`, `task-plan-reviewer.md`, `docs-reviewer.md`, `ui-tests-plan-reviewer.md`), change nothing else: their other prose belongs to another branch.

**The bar you apply.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: an agent, command or instruction file carries only what its reader must do, the facts it needs to do that, and every edge case, each rule stated as a direct instruction, never the argument for it. A sentence that settles which of two rules wins is a rule, and it stays.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the reader acts on stays, reworded or not.
- **Every copy reads the same.** Where the old text was identical across files, the new text is identical across files. Where copies differed in a word, keep that difference and nothing else.
- **Literals stay byte-identical:** frontmatter, every heading, every bold label another file cites, every `${CLAUDE_PLUGIN_ROOT}` citation and every `<placeholder>`.
- **The per-cut check.** Before each edit, run from the checkout root: `git grep -n -F -e '<a distinctive substring of the old sentence>' -- plugin cli docs scripts .claude README.md ARCHITECTURE.md devscene-flow-host devscene-run-report graphscene docs-retrieval-service`. Ignore hits under `docs/work-report-research/`, a dated research record. Every other file that carries its own copy of the sentence must be one of this task's targets. A file that quotes or cites the sentence means it stays. A fragment inside a different sentence does not count. Record under **Deviations from plan:** any copy the check finds outside the targets, and leave that block unchanged everywhere.
- **Tests.** No edit below removes a phrase a test pins; this was checked against `cli/test` and the Python suites. A hit in a test file means an edit this plan did not foresee: the phrase is not kept because a test pins it, and this layer cannot edit the test, so return an `outcome` of `blocker` naming the test file and the phrase.

### Targets

- `plugin/agents/task-plan-writer.md`
- `plugin/agents/qa-tester.md`
- `plugin/agents/qa-tester-mobile-mcp.md`
- `plugin/agents/qa-tester-mobile-maestro.md`
- `plugin/agents/ui-tests-plan-writer.md`
- `plugin/agents/docs-writer.md`
- `plugin/agents/conventions-writer.md`
- `plugin/agents/conventions-reviewer.md`
- `plugin/agents/architecture-reviewer.md`
- `plugin/agents/branch-reviewer.md`
- `plugin/agents/business-parity-reviewer.md`
- `plugin/agents/review-plan-reviewer.md`
- `plugin/agents/skeptic-reviewer.md`
- `plugin/agents/task-plan-reviewer.md`
- `plugin/agents/docs-reviewer.md`
- `plugin/agents/ui-tests-plan-reviewer.md`

**Work:**

- [ ] **The conventions-document location clauses.** Leave the rest of each bullet unchanged.
  - In the `## Read first` bullet opening ``- **Every conventions document `<layer_path_map>` names**`` of `task-plan-writer.md`, `qa-tester.md`, `architecture-reviewer.md`, `branch-reviewer.md`, `business-parity-reviewer.md`, `review-plan-reviewer.md`, `skeptic-reviewer.md` and `task-plan-reviewer.md`, replace ``— the documents `init` generates at those configured paths (conventionally under `.claude/context/`), one per distinct `layers[].conventions` value.`` with ``— one per distinct `layers[].conventions` value.``
  - In the `## Read first` bullet opening `- **The conventions document of the layer that owns the application's surfaces**` of `ui-tests-plan-writer.md` and `ui-tests-plan-reviewer.md`, replace ``— the document `init` generates at that layer's configured `layers[].conventions` path (conventionally under `.claude/context/`); take the pairing from `<layer_path_map>`.`` with ``— take the pairing from `<layer_path_map>`.`` In `ui-tests-plan-reviewer.md` this is the only edit; change nothing else in that file.
- [ ] **The phase-off skip sentence.** Keep each `**Skip this phase unless …**` lead sentence and replace only the text named here:
  - In `ui-tests-plan-writer.md`, replace `With the phase off the project runs no interactive tests. A dispatch that arrives anyway is a caller bug, not a licence to improvise — read nothing, write` with `On a dispatch with the phase off, read nothing, write`.
  - In `qa-tester.md`, `qa-tester-mobile-mcp.md` and `qa-tester-mobile-maestro.md`, replace `With the phase off the project runs no interactive tests. A dispatch that arrives anyway is a caller bug, not a licence to improvise — read nothing, drive nothing,` with `On a dispatch with the phase off, read nothing, drive nothing,`.
  - In `docs-writer.md`, replace `With the phase off the project keeps no documentation corpus. A dispatch that arrives anyway is a caller bug, not a licence to improvise — research nothing,` with `On a dispatch with the phase off, research nothing,`.
  - In `docs-reviewer.md`, replace ``With the phase off the project keeps no documentation corpus, so no `docs-writer` ever ran and there is no document to review. A dispatch that arrives anyway is a caller bug, not a licence to improvise: read no document,`` with `On a dispatch with the phase off, read no document,`.
- [ ] **The dispatch-wire sentence.**
  - In `conventions-writer.md`, replace ``**The argument names and the return field names below are the wire between you and the flow that dispatches you — a renamed field silently breaks the caller's parse**, so do not decorate, translate or reorder them.`` with `**Never decorate, translate or reorder the argument names and the return field names below.**`
  - In `docs-writer.md` and `docs-reviewer.md`, replace ``**The argument names and the return field names below are the wire between you and the flows that dispatch you — a renamed field silently breaks the caller's parse**, so do not decorate, translate or reorder them.`` with the same new sentence.
  - In `conventions-reviewer.md`, replace ``**The argument names and the return field names in this file are the wire between you and the flow that dispatches you — a renamed field silently breaks the caller's parse**, so do not decorate, translate or reorder them.`` with `**Never decorate, translate or reorder the argument names and the return field names in this file.**`
  - Keep every sentence before and after it in each paragraph, among them `Every name below is spelled exactly as the writer's own contract spells it.` in `conventions-reviewer.md`.
- [ ] **The clauses `conventions-writer.md` and `conventions-reviewer.md` share.** Make each edit in both files:
  - In the `<scripts_dir>` row, cut ` — a harness fact the policy must exempt, not an adopter rule inferred from a generated script`, so the sentence ends `for the subject strings the flow emits.`
  - In `## Invocation contract`, replace `The dispatch is prose, not a keyed block: read the values out of it however they are worded.` with `Read the values out of the dispatch however they are worded.`
  - In the build-output clause, cut `, which anticipates output rather than evidencing it`. In the writer that leaves `never off an ignore rule.`; in the reviewer's check (3) it leaves `never by an ignore rule — a rule naming an emitted file the build configuration does not enable is the finding.`
  - In the adopter-prose paragraph, cut `: a rule an implementer reads binds regardless of who wrote it`. The writer's `## The fix dispatch` sentence becomes ``**Adopter prose carried over by `action: merge` is corrected like any other line**.``, followed by `The correction is **bounded**`. In the reviewer's false positive (b), the sentence ends `is graded exactly like any other line.`
- [ ] **The read-the-writer clause.** In `conventions-reviewer.md`, replace `Take the strings from it rather than from memory, so writer and reviewer cannot disagree.` with `Take the strings from it rather than from memory.` In `docs-reviewer.md`, replace `take the strings from it rather than from memory, so writer and reviewer cannot disagree.` with `take the strings from it rather than from memory.`

**Verification:**

- `git grep -l -F -e "generates at those configured paths (conventionally under" -e "generates at that layer's configured" -e "not a licence to improvise" -e "are the wire between you and the" -e "a harness fact the policy must exempt" -e "which anticipates output rather than evidencing it" -e "binds regardless of who wrote it" -e "so writer and reviewer cannot disagree" -e "The dispatch is prose, not a keyed block" -- plugin` prints nothing.
- `git grep -l -F -e '— one per distinct `layers[].conventions` value.' -- plugin/agents` prints exactly the eight files the first **Work:** bullet's first sub-bullet names. `git grep -l -F -e '** — take the pairing from `<layer_path_map>`.' -- plugin/agents` prints exactly `ui-tests-plan-writer.md` and `ui-tests-plan-reviewer.md`. `git grep -l -F -e 'On a dispatch with the phase off, read nothing, drive nothing,' -- plugin/agents` prints exactly the three QA files.
- `git diff -U0 HEAD` touches only the target files and only the sentences named above. It changes no frontmatter line, no heading, no `### Return fields` line, no line of `## Minimal prose — every line carries a rule` and no line of `## Unsolicited dispatch guidance`.
- Each edited paragraph still states every behaviour it stated before: the phase-off stop and its return, the never-reorder rule, the one-probe exemption and its no-other-rule bound, the read-however-worded stop condition, the build-output source rule and the bounded merge correction.

**Deviations from plan:** None to the edits. The per-cut check found three hits outside the targets, each judged a fragment inside a different sentence rather than a copy, so no block was held back: `docs/analyze.md` → **(a) A mode on the existing pair** (`so writer and reviewer cannot disagree about a contract that exists twice`) and **(f) `action: merge` adopter prose** (`a rule an implementer reads binds regardless of who wrote it`, design rationale for the rule); `docs/development.md` → the corpus-content criterion **(v)** (`never against an ignore rule, which anticipates output rather than evidencing it`, a hand-gate criterion worded as "graded against … is the failure", not check (3)'s "supported only by … is the finding"). These docs keep their wording; whether they should follow is outside this task.

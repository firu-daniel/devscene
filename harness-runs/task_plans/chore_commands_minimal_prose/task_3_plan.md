### Task 3 — Bring prompt, qa-test, the semi-autonomous plan start, the user-review fix-plan start and `README.txt` to the bar

**Goal:** Cut every line no named reader needs from four command files and from the directory's `README.txt`: rationale, narrative, and descriptions of what another component does with the result. Every instruction, fact, edge case and quoted literal stays.

**The bar you apply.** Use `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. For each line, ask: if it were deleted, which named reader would reach the wrong answer? Keep the line only if you can name one.
- The four command files take its **stricter bar** for agent, command and instruction files: carry only what the reader must do, the facts it needs to do that, and every edge case. Their reader is the session running the command.
- `README.txt` is not loaded at run time; its reader is a maintainer adding or editing a command. Keep what that maintainer must know to place, cite or name a command file correctly.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case a reader acts on stays, reworded or not.
- **Every literal another file quotes or cites stays byte-identical**: wire strings, sentinel lines, every heading, and every step number another file cites.
- **This branch edits no test.** Make no cut that touches a phrase a test pins.
- **The per-cut check.** Before removing or rewording a sentence, run `git grep -nF -e '<a distinctive substring of it>' -- plugin cli docs scripts devscene-flow-host devscene-run-report graphscene README.md ARCHITECTURE.md` from the checkout root. A hit outside the file that quotes or cites the sentence means it stays. A hit that only shares the words in an unrelated sentence does not. Record each sentence the check made you keep under **Deviations from plan:**.
- A cut listed below that the per-cut check refuses stays in the file. A sentence not listed below that you judge fails the bar may be cut only after the same check, and is recorded under **Deviations from plan:**.

### Targets

- `plugin/commands/branch-prompt.md`
- `plugin/commands/branch-qa-test.md`
- `plugin/commands/branch-start-plan-semi-autonomous.md`
- `plugin/commands/branch-start-user-review-fix-plan.md`
- `plugin/commands/README.txt`

**Pinned in these files — never edit these** (the cuts below avoid them):
- `branch-prompt.md` step 2 as a whole. `plugin/instructions/task_prompt_writing.md` cites it, as `${CLAUDE_PLUGIN_ROOT}/commands/branch-prompt.md` → `## Steps`, step 2, for how a branch name is formed.
- `branch-prompt.md` step 1's `<MAIN_REPO>` resolution clause, from `the path a bare \`printenv DEVSCENE_MAIN_REPO\` prints` to `and a stop with its sentence when it resolves none` (`cli/test/main-repo-resolution-corpus.test.mjs`). Also its `Wraps …`-equivalent clause, `It wraps the "Drop a task prompt" step of \`${CLAUDE_PLUGIN_ROOT}/docs/AUTONOMOUS_FLOW.md\``.
- `branch-prompt.md`'s `## Context` sentence naming the watcher, `The watcher (\`<scripts_dir>/autonomous-watcher.sh\`) picks the file up…`. The `<scripts_dir>` row says this file names the watcher "as the process that consumes the drop".
- `branch-prompt.md` step 4's citation `the conditions restate \`cli/templates/scripts/lib/harness-run-lib.sh\` → \`hr_run_copy_live_var\``, which ties the mirrored checks to their owner.
- The step 1 working-directory paragraph of `branch-start-user-review-fix-plan.md`, which seven commands carry byte-identical. Also `branch-qa-test.md`'s step 1, the same paragraph.
- `README.txt`'s last paragraph, `Why this file is README.txt and not README.md: …`, and the quoted error `"frontmatter: No frontmatter block found"`.

**Work:**

- [ ] **`branch-prompt.md`.**
  - In step 3, cut `— a wrong slug creates a stray branch + run copy and is hard to reverse`.
  - In step 4, cut the sentence opening `Check (c) matters because the watcher leaves a drop sitting in the inbox`, through `would silently overwrite the queued prompt.`. Also cut the closing parenthetical `(The watcher also rejects a same-branch re-drop, but catching it up front gives a cleaner experience.)`. All three checks and the instruction to surface and ask stay.
  - In step 5, cut `(the watcher adds the timestamp only when archiving)`. The rule "no timestamp prefix" stays.
- [ ] **`branch-qa-test.md`.**
  - In the driver statement before `## Resolved values`, cut `That is the same terminal outcome the \`qa-tester\` returns on its own driver gate; stopping here simply avoids starting a server first.`. Keep the stop rule and the sentence `Dispatch is unchanged either way — it is always by the single name \`qa-tester\`, never a per-driver name.`.
  - In the `## Context:` heading line, cut `— that is what the implement flows (\`/devscene:branch-implement-review\`, or the semi-autonomous QA loop) are for` and the sentence `This mirrors the supervised, present-and-stop discipline of \`/devscene:branch-review\`.`.
  - In step 4, cut `A server started here would sit outside that start/teardown ownership.`.
  - In step 5, cut `It is the canonical supervised QA flow this command chains to.`.
- [ ] **`branch-start-plan-semi-autonomous.md`.**
  - In `## Context`'s first paragraph, cut `(catching layer-placement / dependency-direction issues in the plan before any code is written)`.
  - In the second paragraph, cut `— catching contract, threshold and predicate deviations before any code is written —`, keeping the sentence grammatical.
  - In the third paragraph, cut `Consumers read only their slice; the writer authors the whole set in one pass so cross-task coherence holds.`.
  - In the fourth paragraph, cut `The QA phase of \`/devscene:branch-implement-plan-semi-autonomous\` consumes this UI-test plan to drive browser QA during implementation.`.
  - In the parity-framing paragraph, cut `; that constraint is what the writer and the parity reviewer are checking against`.
  - In `## Note`, cut `— no separate step is needed to generate it`. `Do not auto-proceed.` stays.
- [ ] **`branch-start-user-review-fix-plan.md`.**
  - In `## Context`'s first paragraph, cut the clause `— the first catching \`<parity_vocabulary>\` business-logic deviations in the *planned* fixes before the user approves, the second catching layer-placement / dependency-direction issues in the *planned* fixes before the user approves and before any code is written —`.
  - Also cut `The semi-autonomous orchestrator does NOT auto-trigger this command — it only points users here at the end of Phase D.`.
  - `<parity_vocabulary>` then appears nowhere in the body. Remove its row from `## Resolved values` and change the lead-in's count from "three resolve" to "two resolve". Before removing the row, confirm with `git grep -nF -e '<parity_vocabulary>' -- plugin/commands/branch-start-user-review-fix-plan.md` that the row is the only remaining hit.
- [ ] **`README.txt`.**
  - Cut the history sentences from `Roadmap item 5` through `the five run-control entry points.`.
  - Reword `Not every command here is a \`branch-*\` one: item 15 added \`/devscene:analyze\`, the supervised first-session command that fills the conventions documents \`init\` writes as skeletons from the adopted repository's real code.` to state what `/devscene:analyze` is without the roadmap item. For example: "`/devscene:analyze` is the supervised first-session command that fills the conventions documents `init` writes as skeletons from the adopted repository's real code."
  - In the citation sentence, cut `, the only form that resolves under both a git-sourced install and a directory-sourced one`.
  - Keep the directory's purpose, the `read-mention` and `write-task-prompt` sentences, and the last paragraph whole. The file stays plain text with its underlined title.

**Verification:**

- `git diff HEAD -- plugin/commands/branch-prompt.md plugin/commands/branch-qa-test.md plugin/commands/branch-start-plan-semi-autonomous.md plugin/commands/branch-start-user-review-fix-plan.md plugin/commands/README.txt` changes no frontmatter line and no line starting with `#`, with one exception: `branch-qa-test.md`'s `## Context:` line, whose text after the colon is prose this task trims. The `## Context:` prefix itself stays. Its only `## Resolved values` change is the `<parity_vocabulary>` row and lead-in count in `branch-start-user-review-fix-plan.md`.
- In `branch-prompt.md`, `git grep -nF -e 'prints, else the path' -- plugin/commands/branch-prompt.md` still prints a match, and so do the step 2 slug rule and the `hr_run_copy_live_var` citation.
- Every token each `## Resolved values` table declares still appears in its file's body. Every placeholder its lead-in lists still resolves where the lead-in says.
- Every step the session acts on has a surviving statement, checked against each file's `git show HEAD:<path>`: the propose-and-confirm, the three collision checks, the verbatim write, the QA driver stop, the no-dev-server rule, the parity and QA phase gates, and the single gate that applies when `phases.parity` is `false`.

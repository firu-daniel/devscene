### Task 4 — Bring the semi-autonomous implement commands and the three autonomous engine commands to the bar

**Goal:** Cut every line no named reader needs from five orchestrator entry commands. That covers rationale, narrative, and maintainer guidance no run acts on. It also covers the summaries of fork and core content that each file restates twice or that the fork it enters already owns. Every instruction, fact, edge case and quoted literal stays.

**The bar you apply.** Use `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`, its **stricter bar** for agent, command and instruction files: carry only what the reader must do, the facts it needs to do that, and every edge case. For each line, ask: if it were deleted, which named reader would reach the wrong answer? Keep the line only if you can name one. The reader is the orchestrator session each command starts, which then enters the fork the command names.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the orchestrator acts on stays, reworded or not.
- **Every literal another file quotes or cites stays byte-identical**: wire strings, sentinel lines, every heading, and every step number another file cites.
- **This branch edits no test.** Make no cut that touches a phrase a test pins.
- **The per-cut check.** Before removing or rewording a sentence, run `git grep -nF -e '<a distinctive substring of it>' -- plugin cli docs scripts devscene-flow-host devscene-run-report graphscene README.md ARCHITECTURE.md` from the checkout root. A hit outside the file that quotes or cites the sentence means it stays. A hit that only shares the words in an unrelated sentence does not. Record each sentence the check made you keep under **Deviations from plan:**.
- A cut listed below that the per-cut check refuses stays in the file. A sentence not listed below that you judge fails the bar may be cut only after the same check, and is recorded under **Deviations from plan:**.

### Targets

- `plugin/commands/branch-implement-plan-semi-autonomous.md`
- `plugin/commands/branch-implement-user-review-semi-autonomous.md`
- `plugin/commands/branch-start-plan-autonomous.md`
- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/commands/branch-start-docs-autonomous.md`

**Pinned in these files — never edit these** (the cuts below avoid them):
- `branch-start-plan-autonomous.md` steps 1–4, untouched. The flow host's setup graph moves them (`devscene-flow-host/tests/core_agreement.py` → `CORE_FOR_FLOW`, `"task_setup"`). `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` quotes step 4's "Confirm the task prompt exists", and `devscene-flow-host/src/devscene_flow_host/records/worktree_branch.py` cites step 3's `git branch --show-current`.
- The heading `## Two entry points, one engine`, cited by the `<gate_launcher>` rows of `plugin/instructions/plan_orchestration_instructions_autonomous.md` and `plugin/instructions/user_review_fixes_instructions_autonomous.md`. Also its bullets (a) and (b), which those rows tell apart.
- Every `<MAIN_REPO>` resolution clause, from `the path a bare \`printenv DEVSCENE_MAIN_REPO\` prints` to `and a stop with its sentence when it resolves none`. That includes the second copy in `branch-start-user-review-fix-autonomous.md` step 2: `cli/test/main-repo-resolution-corpus.test.mjs` → `CLAUSE_COUNT_OVERRIDES` counts two in that file. Every `| \`<MAIN_REPO>\` | derived at runtime | …` row and its sentence `Spell it as a literal absolute path in the command, never through a substitution or a variable.` also stay.
- Every `bash <MAIN_REPO>/<scripts_dir>/push-branch.sh <repo_root>` spelling, the `## Hard boundary` sections and the `<protected_branches>` rows. The three autonomous commands carry these as near-identical copies, so leave them as they are.
- The prompt-injection-screen pointers in all three autonomous commands, which are on `plugin/instructions/prompt_injection_screen.md`'s roster.
- The `## Retaining improvement observations — read before step 1` sections.
- The `## Mode contract — bindings` and override names steps 5–7 cite, and each step's "Do not duplicate or reinterpret" instruction.
- The step 1 working-directory paragraph both semi-autonomous files carry, which seven commands carry byte-identical.
- The step 3 halt message block in `branch-implement-user-review-semi-autonomous.md`, and its phrase `passed in by the calling command — use that path verbatim`.

**Work:**

- [ ] **`branch-implement-plan-semi-autonomous.md`.**
  - Replace `## Context`'s first sentence and the phase bullet list (`- **Phase A:** …` through `- **Phase D:** …`) with one sentence: this is the semi-autonomous variant of `/devscene:branch-implement-plan`, it runs every phase of the plan without supervision, and it stops at Phase D for the user's hands-on review. The phases, their gates and their caps are the core's, which step 4 enters through the fork.
  - In the orchestrator paragraph, cut `The whole flow is built on context discipline — `. Keep the three "never" instructions as direct instructions.
  - In step 3's clean-tree bullet, cut `— uncommitted changes would get caught in the first task's commit`.
  - After the bullet list goes, `<parity_vocabulary>` appears nowhere in the body: its only use was the Phase A1.5 bullet. Remove its `## Resolved values` row and change the lead-in from "three resolve from" to "two resolve from". Before removing the row, confirm with `git grep -nF -e '<parity_vocabulary>' -- plugin/commands/branch-implement-plan-semi-autonomous.md` that the row is the only remaining hit.
- [ ] **`branch-implement-user-review-semi-autonomous.md`.**
  - Replace `## Context`'s second paragraph, the one opening `**Phase A (fixes) followed by a QA phase and a Run gates phase.**`, with one sentence. It states that the flow runs Phase A, then Phase QA (gated on `phases.qa`), then Phase G, then Phase D, as `user_review_fixes_instructions_core.md` defines them, and that it has no Phase B and no Phase C. Drop the rationale for having no Phase B.
  - In the orchestrator paragraph, cut `The whole flow is built on context discipline — `. Keep the dev-server lifecycle parenthetical, which is the one exception to "you run nothing".
  - In step 3, cut `The supervised \`/devscene:branch-start-user-review-fix-plan\` command exists for that and the user invokes it out-of-band.`. Also cut `— uncommitted changes would get caught in the first item's commit`.
- [ ] **`branch-start-plan-autonomous.md`.**
  - Cut `## Context`'s second paragraph, `It reuses the shared instruction canon by reference…`, and its two bullets, **Planning** and **Implementation**. Steps 4–6 state the screen, both forks, their binding values and their overrides.
  - In the execution-context paragraph, cut its last sentence, `It does not create run copies, write to a central log, or send notifications.`.
  - In `## Two entry points, one engine`, cut `This is the de-risking validation point and` from bullet (a), keeping the rest of the sentence grammatical. Cut the paragraph opening `A thin \`-watch\` wrapper is acceptable **only**`.
  - Cut `## Note` and its paragraph. Keep the heading only if `git grep -nF -e 'branch-start-plan-autonomous.md' -- plugin docs` shows a citation of it.
- [ ] **`branch-start-user-review-fix-autonomous.md`.**
  - Cut `## Context`'s second paragraph, `It reuses the shared instruction canon by reference…`, and its two bullets, **Fix-plan writing** and **Fix implementation**. Steps 6–7 state both forks, their binding values and their overrides.
  - Cut the execution-context paragraph's last sentence, `It does not create run copies, write to a central log, or send notifications.`.
  - In `## Two entry points, one engine`, cut `This is the de-risking validation point and` from bullet (a). Cut the `A thin \`-watch\` wrapper…` paragraph.
  - In step 5, cut the sentence opening `By the time this step runs, the screen has committed any re-screened edit`.
  - Cut `## Note` and its three paragraphs: the per-run statistics, **Round-aware by inheritance**, and **Manual smoke validation**. Keep the heading only if `git grep -nF -e 'branch-start-user-review-fix-autonomous.md' -- plugin docs` shows a citation of it. Leave step 2's `<MAIN_REPO>` restatement as it is.
- [ ] **`branch-start-docs-autonomous.md`.**
  - In `## Context`, cut `because documentation has no code-shaped risk surface`, so the sentence reads "It is **much leaner than the code engine**. There is:". In the reviewers bullet, cut `**do not apply to prose** and `, leaving "…and the interactive-test (QA) phase are not run."
  - In `## Two entry points, one engine` bullet (a), cut `Simplest for validating the flow on a short checklist.`.

**Verification:**

- `git diff HEAD -- plugin/commands/branch-start-plan-autonomous.md` changes nothing from `## Steps` through the end of step 4.
- No heading named in the pinned list is gone. Check with `git grep -nF -e '## Two entry points, one engine' -e '## Retaining improvement observations — read before step 1' -e '## Hard boundary' -- plugin/commands`.
- `git grep -c -F -e 'prints, else the path' -- plugin/commands` prints, for each of the five files, the same count as `git grep -c -F -e 'prints, else the path' HEAD -- plugin/commands`. The same holds for `Spell it as a literal absolute path in the command, never through a substitution or a variable.`.
- Every token each `## Resolved values` table declares still appears in its file's body. The binding names the autonomous lead-ins list (`<terminal_handoff>`, `<existing_artifact_decision>`, `<escalate>` / `<ask>`, `<per_unit_review>`, `<commit_call>`, `<repo_root>`, `<app_root>`) still appear in the steps.
- Every instruction the orchestrator acts on has a surviving statement, checked against each file's `git show HEAD:<path>`: entering through the fork, the phase gates, no approval gate and fall-through, the kill switch, the prompt-injection screen and its placement, the tree-state precondition, the round hand-off of `<fix_plan_path>` / `<fix_finding_dir>`, the observation-retention read, the push and protected-branch boundary, and that the command creates no run copy.

**Deviations from plan:**
- No listed cut was refused by the per-cut check: every distinctive substring of every cut sentence hit only its own command file over `plugin cli docs scripts devscene-flow-host devscene-run-report graphscene README.md ARCHITECTURE.md` (the one outside hit, `devscene-flow-host/tests/test_commit_points.py`'s `commit-on-branch.sh --unit review_item exited 1` assertion, is an unrelated error string). No unlisted sentence was cut.
- `## Note` dropped from both autonomous files: `git grep -nF -e 'branch-start-plan-autonomous.md' -e 'branch-start-user-review-fix-autonomous.md' -- plugin docs` shows no citation of either `## Note` heading. The point-in-time review `docs/tracescene-research/reviews/01-reporting-as-built.md` → **MF2** reports a grep for `run_summaries` hitting `branch-start-plan-autonomous.md`; that hit was the cut `## Note` paragraph, so the review's grep result is now stale. It is a dated research artifact, not edited.
- `branch-implement-user-review-semi-autonomous.md`: the replacement sentence carries the Phase QA gate as the existing literal **Skip this phase unless `phases.qa` is `true` in `devscene.config.json`.**, rather than a reworded "gated on `phases.qa`".

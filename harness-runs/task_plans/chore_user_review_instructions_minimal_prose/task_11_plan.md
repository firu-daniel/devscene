### Task 11 — Bring the fixes core's QA and Run gates phases to the bar

**Goal:** Phase QA tells the reader to follow the orchestration core's Phase E and then retells it. Leave the gate, the round, the augment and the few substitutions.

**Depends on:** Task 10, which edited the first half of this file; Task 16, after which the README that `init` ships no longer cites QA.0 for the reason cut here. Task 12 owns Phase D and what follows.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it.

**Literals that stay byte-identical:** every heading, `### QA.0 Resolve the round suffix, then augment the UI-test plan` included; the sentence `**Skip this phase unless `phases.qa` is `true` in `devscene.config.json`.**`; the fenced augment prompt, which `plugin/agents/ui-tests-plan-writer.md` carries byte for byte; the `ls -d` command; `MAX_QA_ROUNDS = 3`.

### Targets

- `plugin/instructions/user_review_fixes_instructions_core.md`

**Work:**

- [ ] **Phase QA, lead.** Keep the first paragraph: the gate, where a ledger flow reads it, the other two skips, and where each skip goes. Replace the rest, down to `### QA.0`, with one sentence: ``After Phase A, augment the UI-test plan (QA.0), then run the orchestration core's Phase E over it (QA.1+). Never skip because `<ui_test_index>` is absent: QA.0's writer decides.`` This cuts the second paragraph, the blockquote and the paragraph comparing the two flows.
- [ ] **QA.0.**
  - Step 1: keep the command, the two suffix cases and that the mirrored root takes the same suffix. Cut the account of which flow may have written which folder, keeping `never reuse an existing folder`.
  - Step 2: keep the safety contract, the heartbeat example and the prompt, sent in every case. Cut the clause on where the prompt's single source is. Cut the two bullets on what the writer does with and without a plan: its own definition states them.
  - Replace the paragraph `**No plan review here — deliberate.**` with ``Do not dispatch `ui-tests-plan-reviewer` on the augmented plan.``
  - Keep the four return routes.
- [ ] **QA.1+.** Keep the instruction to run Phase E verbatim, with these substitutions only:
  - both QA folders and the round start from QA.0's `<round>`, and each re-test takes the next free one;
  - `MAX_QA_ROUNDS = 3` counts the rounds of this phase, not the folder suffix;
  - this file's safety contract governs every dispatch and its cap counts them;
  - heartbeats carry the `QA` tag, with the two examples.

  Cut the bullet that restates the qa-tester dispatch, the mark-pass call, the server lifecycle, the aggregation and the fix loop, and the bullet that restates the skip of `[x]` tests. Phase E states all of it. Keep the closing paragraph: tear the server down on `PASS` and go to Phase G; tear it down before any halt.
- [ ] **Phase G.** Keep when it runs, the instruction to run the cited phase verbatim, that it is the only step that runs `<test_cmd>` or the whole-tree `<typecheck_cmd>`, and the three substitutions. Cut `This section restates no step of it.`

**Kept without change, and who needs it:**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| The gate's ledger clause and the marker's two grounds | A resumed orchestrator that reads a changed configuration and runs a phase the round skipped. |
| `no dev server, no browser, no qa-tester dispatch` | An orchestrator that starts a server for a phase that is off. |
| The four return routes of QA.0 | An orchestrator that runs QA on an incomplete plan, or takes `no_ui` for an error. |
| The cap clause | An orchestrator that starts at folder 4 and believes the cap is already spent. |
| `It is the only step of this flow that runs <test_cmd>` | An orchestrator that runs the suite after Phase A to be sure. |

**Where the cut facts live.** Why the augment gets no second review, and why QA.0 always dispatches the writer: `docs/instruction-files.md` section 7. For an adopter, why the augment is not re-graded: `cli/templates/state-dir/ui_test_plans/README.md`. What the writer does in each case: `plugin/agents/ui-tests-plan-writer.md` → `## Invocation contract`. How QA runs: `plan_orchestration_instructions_core.md` → `## Phase E — QA testing`. Nobody needs the rest.

**Verification:**

- For each rule cut from QA.1+, Phase E of `plan_orchestration_instructions_core.md` states the same rule. Where one is missing there, keep it here and record it under **Deviations from plan:**.
- The augment prompt is identical to the one in `plugin/agents/ui-tests-plan-writer.md`.
- Each of these has one route: QA off; `R4` seeded `[-]`; `no_ui`; a question from the writer; no existing plan; every test already `[x]`; a `PASS`; a halt with the server up.

**Deviations from plan:**

- The cut skip-`[x]` bullet also said that tests the augment adds or revises are `[ ]` in the index. Phase E does not say it. It was not kept: it describes the writer's output and gives the orchestrator nothing to do. `plugin/agents/ui-tests-plan-writer.md` says `you write every entry at `[ ]``, but does not say outright that a revised test already at `[x]` goes back to `[ ]`; E.1 skips such a test if it does not. That file is not a target of this task.

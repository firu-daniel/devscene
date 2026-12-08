### Task 5 — Bring the mode contract, the ledger module and the flow descriptions in line with the review-question park

**Goal:** Four plugin files describe the old rule, or a vocabulary the new rule widens. Correct each in a few words. When this task lands, the binding vocabulary, the ledger's meaning of `*g`, the autonomous flow description and the semi-autonomous command's phase summary all agree that a review question stops the run and asks the user.

**Depends on:** Tasks 2 and 3. The contract this task describes, as those tasks define it:
- **Task 2** widens `<park_answer_lookup>` to yield the pairs of a park naming a given string: a Phase G park's `<test_fix_plan_path>`, or a review park's `Review park: <index path>` line.
- **Task 2** commits the reviewer's index before every review-question park, with a commit that flips no ledger entry.
- **Task 3** makes `<ask>` park for a review question without consulting the ask-vs-assume policy.
- `Bg` still flips after B.3, and `C2g` after C2.3 or a clean `PASS`.

This task restates none of those bodies: it repoints and widens the words that now say something else.

**Story-wide constraints this task acts on:**
- **No heading changes.** `plugin/docs/README.md` sweeps for citers of `AUTONOMOUS_FLOW` headings, and `plugin/instructions/mode_contract.md` headings are cited across the corpus (`.claude/context/plugin.md` → `## Citation`).
- **No line coordinate goes into any file.**

### Targets

- `plugin/instructions/mode_contract.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/commands/branch-implement-plan-semi-autonomous.md`

**Work:**

- [ ] **`plugin/instructions/mode_contract.md` → `## Binding vocabulary`, the `<park_answer_lookup>` row.** Widen *"a Phase G park's complete question/answer pairs for a given `<test_fix_plan_path>`"* so it also covers the orchestration core's review-question park, whose pairs are the ones naming a given `Review park: <index path>` line. Keep the rest of the row: the `none` value and its rule.
- [ ] **`plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3`, the `**Planning entries are coarse on purpose.**` paragraph.** Where it defines `*g` as *"a review is committed, or the reviewer passed clean and wrote none"*, add one sentence:
  - A review committed before a review-question park does not resolve `Bg` or `C2g`.
  - That entry stays `[ ]`, so §1.7 re-enters the phase.
  - There, `plan_orchestration_instructions_core.md` → `## Review questions — every one parks` → **A resumed session.** decides whether to re-dispatch with the answers or generate again.
- [ ] **`plugin/docs/AUTONOMOUS_FLOW.md`, the paragraph opening `What makes it rare enough to be useful is the **ask-vs-assume policy**`.** The sentence *"One halt sits outside that policy: the Phase-D completion check …"* is false today and becomes more so with this branch. Rewrite it to name every park that is outside that policy:
  - the Phase-D completion check;
  - a workflow park point (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_autonomous.md` → **A workflow park point.**);
  - a review question from Phase B or C2, whose answer goes back to the reviewer that raised it.
- [ ] **`plugin/commands/branch-implement-plan-semi-autonomous.md`, the `- **Phase B:**` and `- **Phase C2:**` summary bullets.** Add to each a clause saying that a question from that reviewer stops the session and asks you, and that your answer goes back to the reviewer before the meta-review. No other line of the command changes.

**Verification:**

- Run `grep -c 'Review park: ' plugin/instructions/mode_contract.md`. It must print `1`.
- Run `grep -c 'One halt sits outside' plugin/docs/AUTONOMOUS_FLOW.md`. It must print `0`.
- Run `grep -n 'review-question park' plugin/instructions/autonomous_pause_and_ledger.md`. Its one hit must sit in `### 1.3`.
- Run `git diff --stat`. It must list exactly the four target files for this task, each with a small diff and no heading line changed. Check headings with `git diff -U0 | grep -E '^[-+]#'`, which must print nothing.

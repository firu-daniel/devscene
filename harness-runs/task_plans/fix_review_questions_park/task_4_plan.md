### Task 4 — Keep the planning fork from feeding a review-question answer to `task-plan-writer`

**Goal:** When the watcher resumes a run parked on a review question, the engine's planning half runs first. Its `## Override 2 — resumability` case (a) would take every top-level answered pair that is not a Phase G pair or a prompt-injection screen pair, and append it to the `task-plan-writer` dispatch. That would rewrite a converged plan with a code-review answer. Exclude the two review-question origins from case (a), the same way Phase G pairs are already excluded. Then name those pairs in the clarification channel's consume-then-archive contract.

**Depends on:** Task 2, which defines the review-question park in `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks`. The facts this task uses, as Task 2 defines them:
- A review park's question file names exactly the origin `Phase B review questions` or `Phase C2 review questions`.
- Its answer is read only by that core section's answer re-dispatch, on the session's re-entry into Phase B or C2.
- That section judges consumption from the review index's `Park answer consumed:` line, never from where the pair sits. A pair archived under `answered/` before it was read is therefore still found.

The exact origins matter. The existing blocker escalations use `Phase B branch-reviewer` and `Phase C2 skeptic-reviewer`, and they keep their current routing. Match the two review-question origins exactly, never by a `Phase B` or `Phase C2` prefix.

**Where this task stops.** The script-driven planning driver needs no change. `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py` → the module docstring's first bullet returns `PlanningDone` when `P1`, `P2` and `P3` are all resolved, and that is checked before any writer pairs. A Phase B or C2 park only happens after planning has converged.

**Story-wide constraints this task acts on:**
- **The Phase G no-read sentence stays byte for byte.** `cli/test/run-gates-park-answer.test.mjs` cases (c) and (g) slice `## Override 2 — resumability` and require two things in it: the origin `Phase G test-fix-plan-writer`, and the sentence opening ``Before Phase D, never open, quote or summarise a Phase G pair's `answer_<n>.md` ``. Leave both unchanged, and add the new text beside them.
- **Tell a pair from its `question_<n>.md` alone, never by reading its answer.** This is the same rule the fork already applies to Phase G and screen pairs.

### Targets

- `plugin/instructions/task_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] **`## Override 2 — resumability` → case **(a)**.** After the sentence that ends `… so this case or G.0 reads it through that origin.`, add these sentences:
  - **The exclusion:** `**A top-level answered pair whose `question_<n>.md` names the origin `Phase B review questions` or `Phase C2 review questions` is NOT appended to any writer dispatch**: the implementation half's `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` passes it to the reviewer that raised it.`
  - **How to tell one:** `Tell such a pair from its `question_<n>.md` alone, never by reading its answer.`
  - **When case (a) does not fire:** `When only such pairs are pending — alone or with Phase G or screen pairs — this case does not fire either.`
- [ ] **`## Clarification channel — file format (canonical, single source of truth)` → the **Consume-then-archive** bullet.** In the sentence listing who reads which pair, add the review-question pairs next to the Phase G pairs:
  - **Who reads them:** a pair whose question file names `Phase B review questions` or `Phase C2 review questions` is read by that core section's **A resumed session.** when the implementation half re-enters Phase B or C2.
  - **Why an archived pair is not lost:** that check judges consumption from the review index's `Park answer consumed:` line, so a pair archived unread is still found under `answered/`.

**Verification:**

- Run `grep -c 'Phase B review questions' plugin/instructions/task_plan_writing_instructions_autonomous.md` and the same for `Phase C2 review questions`. Each must print at least `2`, one in Override 2 (a) and one in the consume-then-archive bullet.
- Run `grep -c "Before Phase D, never open, quote or summarise a Phase G pair's" plugin/instructions/task_plan_writing_instructions_autonomous.md`. It must print `1`, unchanged.
- Check case (a)'s fall-through by reading the text: when only review-question pairs are pending, (a) does not fire, and the decision falls through to (b), which skips the planning loop because `P1` is `[x]`.

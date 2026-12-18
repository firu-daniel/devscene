# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_7_plan.md` — `mode_contract.md` keeps forbidding the pointer deletion this task makes.**
   Task 7 cuts every `**Shared rationale.**` paragraph, so the planning, fix-planning and user-review-fixes autonomous forks no longer cite the clean-tree section. It updates the class (ii) bullet of `plugin/instructions/mode_contract.md` → `### Sanctioned cross-fork anchors`, but the same section still says "**Do not delete the pointer.** The park/resume contract and the clean-tree invariant both depend on it resolving". The anchor still resolves for its remaining citers (`autonomous_pause_and_ledger.md`, `dispatch_discipline_instructions.md`, `prompt_injection_screen.md`), so nothing fails.
   Source: `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`, which makes that list the closed record of fork-to-fork citations.
   **Fix:** in Task 7's `mode_contract.md` bullet, also narrow that sentence to the pointers that remain.

2. **`task_13_plan.md`, `task_15_plan.md` — `plugin/docs/AUTONOMOUS_FLOW.md` keeps citing the core for run-driver behaviour the core no longer states.**
   The row opening `Routing of the planning loop` cites the headings of Phases A to C2, G and D for what the driver does, and the row opening `Run gates phase` cites `## Phase G — Run gates` after "on the opt-in script-driven path the run driver walks". Tasks 13 and 15 cut that text from those sections. The headings still resolve, but no longer hold the cited content, and a search by distinctive text does not find a pointer made by heading.
   Source: `.claude/context/plugin.md` → `## Citation`, "A citation names the file and the heading it takes content from".
   **Fix:** add `plugin/docs/AUTONOMOUS_FLOW.md` to Task 15's Targets and point the two driver citations at `docs/flow-graph-walker.md`, cited repo-relative. Keep the `### G.1 Run the gates` citation, which concerns the `<gate_launcher>` binding.

3. **`task_3_plan.md` — the roster-maintenance cut removes the text a conventions rule cites as its source.**
   `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` cites `## Who may cite this` in `plugin/instructions/review_files.md` and `plugin/instructions/untrusted_input.md` for the rule that an edit moving a heading updates every member. Task 3 cuts that sentence from both. The rule still stands in the conventions document, so the cut is sound, but that half of its provenance goes stale.
   **Fix:** report it as a `stale-rule` corpus-staleness entry. No implementing task edits the conventions document.

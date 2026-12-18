# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_9_plan.md` — the `Placeholder owner` cells are both fixed text and edited**
   **Fixed text** freezes every `Placeholder owner` cell, and **Verification** requires the fixed cells to be byte-identical. The third Work bullet cuts `(only family 1's core reaches this row)`, which occurs in `plugin/instructions/unit_loop_core.md` only inside the `Placeholder owner` cells of rows `A`, `A1.5.3`, `A2.3`, `C` and `C2.4`. Row `E.3`'s `Placeholder owner` cell ends `— see the footnote`, and the same bullet deletes the three footnotes, so a frozen cell would point at nothing.
   **Raised against:** "The `Placeholder owner` cells, which `plugin/agents/layer-implementer.md` reads to find the phase order." against "In the cells, cut `(only family 1's core reaches this row)`"
   **Must hold:** No cell the task freezes is also one it tells the implementer to edit, and no surviving cell refers to a footnote or named exception the task deletes.
   **Class:** Wrong build
   **Failure:** If the Task 9 implementer makes the third Work bullet's cut, then five cells the task declares fixed change and its byte-identical verification fails; if it keeps them fixed, the cut is left out and row `E.3` points at a deleted footnote.
   **Fix:** In `task_9_plan.md`, freeze only what `layer-implementer` reads from that column: the core's path and `## Setup` in each cell. State that the parentheses in rows `A`, `A1.5.3`, `A2.3`, `C`, `C2.4` and `UR-A` go, and that row `E.3`'s cell loses `— see the footnote` while keeping which core's `## Setup` owns the paths. Also name the two `(see the named exception)` pointers in row `UR-A`, one of which points at the **Review prompt first line.** bullet this task cuts. Match the byte-identical verification bullet to the narrowed list.

2. **`task_13_plan.md` and `task_12_plan.md` — text is kept because a comment or a test names it**
   The task prompt rules this out: *"A comment or docstring that quotes or names a phrase is not a reason to keep the phrase. The branch that cuts the phrase updates the comment"*, and a phrase is never kept *"because a test pins it"*. Task 13 freezes ``**Idempotency:** re-flipping an already-`[x]` `` only because a test comment quotes it (`cli/test/flow-walker-resume.test.mjs`, the comment opening `// §1.6:`), and freezes the **Once, alone** definition only because `cli/test/commit-step-calls.test.mjs` holds it. Task 12 freezes the label **Which switch reaches which entry** only because the docstring of `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py` names it. No Kept row in either file names an agent for these.
   **Raised against:** "and the words ``**Idempotency:** re-flipping an already-`[x]` ``, which a test comment quotes"
   **Must hold:** Every phrase Tasks 12 and 13 freeze is there because a named agent needs it or because another file reads or cites it as a literal; a phrase held only by a comment, docstring or test is open to the bar, with the comment or test updated on this branch.
   **Class:** Wrong build
   **Failure:** If the Task 13 implementer follows **Fixed text**, then it leaves the Idempotency wording uncut on the strength of a test comment, which the task prompt's `## Decided` forbids.
   **Fix:** In `task_13_plan.md`, drop the test-comment reason. Keep the label **Idempotency** because `plugin/instructions/task_plan_writing_instructions_autonomous.md` cites `§1.6 → **Idempotency**`, let the words after it be reworded, and give the **Once, alone** definition a Kept row naming the agent that needs it, as Task 8 does. In `task_12_plan.md`, name the agent that needs the label and items 1 to 4, or let the label be reworded. Where a rewording makes the test comment or the docstring stale, give that edit to a task in the owning layer (`cli`, `devscene-flow-host`) and add its row and derivation to the register.

3. **Shared `## Resolved values` blocks and some frozen sections are kept with no reader named — `task_5_plan.md`, `task_6_plan.md`, `task_9_plan.md`, `task_10_plan.md`, `task_12_plan.md`, `task_15_plan.md`**
   The prompt requires a named reader for *every* sentence kept in a shared block or in a section marked not to be edited, and names two of these blocks as Must Fixes of an earlier branch: the `## Resolved values` lead-in and the `<repo_root>` row. The plan is silent on:
   - the lead-in opening `The tokens below resolve from the adopting repository's`, carried alike by `clarification_digest_instructions.md`, `dispatch_discipline_instructions.md` and `improvement_observations_instructions.md`. Tasks 4, 10 and 15 edit around it and neither cut nor justify it;
   - the long `<repo_root>` row (`Take it from a **bare** …`) in `autonomous_pause_and_ledger.md` (Task 12), `mode_contract.md` (Task 6) and `run_reports.md` (Task 5);
   - points 2 and 3 of `## The test-run rule`, which Task 9 says `stay`;
   - the two fenced §1.3 templates Task 12 freezes, justified only by the parsers that read them.
   **Raised against:** "Points 2, 3, 5, 6 and 8 stay."
   **Must hold:** For each shared block and each section marked not to be edited, the plan either states the cut, in every copy, or names the agent that reaches a wrong answer without each sentence kept.
   **Class:** Wrong build
   **Failure:** If the implementers follow Tasks 4, 5, 6, 10, 12 and 15 as written, then the lead-in and the long `<repo_root>` rows ship unread against the bar with no reader recorded, and the prompt's `## Done when` item on named readers is not met.
   **Fix:** Read each block above against the bar. Put the lead-in's cut, or its reader, in `task_4_plan.md`, which already owns these files' shared rows. Add the `<repo_root>` row's cut or a Kept row to `task_5_plan.md`, `task_6_plan.md` and `task_12_plan.md`; a cut to that row is owed in every file that carries a copy, so extend Task 4's targets and derivation entry D2 if you make one. Add Kept rows for points 2 and 3 to `task_9_plan.md` and for the templates to `task_12_plan.md`.

4. **`task_7_plan.md` and `task_8_plan.md` — the hand-off between them goes through a return Task 8 never sees**
   Task 7 deletes the `Used at` column and tells its implementer to list, in its return, any fact no step states `so that Task 8 adds it`. Task 8 opens with `If its return lists a fact no step states, add it`. A unit's implementer is dispatched with `Implement <heading> from <detail_file>.` (`plugin/instructions/unit_loop_core.md` → `## The unit loop` step 3) and works from its own task file, so one task's return is not an input to the next.
   **Raised against:** "Where one is not, list it in the return so that Task 8 adds it."
   **Must hold:** Everything Task 8 needs from Task 7 is in `task_8_plan.md` itself or in the committed tree.
   **Class:** Wrong build
   **Failure:** If the Task 7 implementer deletes the column and lists a missing fact in its return, then the Task 8 implementer, working from `task_8_plan.md` alone, never receives it and the fact is gone from the loop.
   **Fix:** Do the comparison at planning time: check each fact in the `Used at` column against steps 3 to 5 and the review step, and write into `task_8_plan.md` the exact facts to add, or that there are none. Then drop the return-based hand-off from both files. An alternative is to have Task 7 leave in place any row whose fact no step states, and Task 8 delete it.

5. **`task_5_plan.md` and `task_14_plan.md` — plugin tasks edit a `docs/` file that is not in their targets**
   Both tell a `plugin`-layer implementer to add a missing note to `docs/instruction-files.md`. That file is in the `general` layer, and neither task lists it under `### Targets`.
   **Raised against:** "Each removed note is in `docs/instruction-files.md`; add a missing one there under the matching section."
   **Must hold:** Each task edits files of one layer only, and `### Targets` names every file it may edit.
   **Class:** Broken contract
   **Failure:** If the Task 5 implementer finds a removed note missing and follows the Verification bullet, then a `plugin` unit's commit carries an edit to `docs/instruction-files.md`, a `general`-layer file outside its Targets.
   **Fix:** In both files, replace the instruction to add with the route Task 13 uses: a note that has no home stays in the plugin file and is named in the return. Task 17 already reads `docs/instruction-files.md` against the plugin files; if it should also move such leftovers, say so in `task_17_plan.md` in a form it can find in the tree, not through a return.

## Should Fix
- **Story index, `## Scope register` — D3 misses two documents that describe `mode_contract.md`.** `plugin/docs/README.md` says the single instruction-body mention of `AUTONOMOUS_FLOW.md` is in `instructions/mode_contract.md`; Task 6 removes that mention. `plugin/docs/AUTONOMOUS_FLOW.md` describes the five rules as they read before Task 6 rewrites them (`the five rules that keep a pair honest`). No derivation entry reaches either. Task 6's search of `mode_contract.md` citations would find both, but they have no row and are not targets. Widen D3 to: `git grep -l -F -e 'Who may cite this' -e 'named above may activate it' -e 'Sanctioned cross-fork anchors' -e 'Which files use this' -e 'returns hits only under' -e 'mode_contract.md|Ein' -e 'git grep -Ein' -e 'activation' -e 'single instruction-body mention' -e 'that keep a pair honest' -- plugin cli/test scripts docs/analyze.md docs/development.md docs/sandbox-verification.md docs/structured-agent-returns.md .claude`, then add both rows and both targets.
- **`task_1_plan.md` — the config check does not read the edited file.** `npm run validate:config` validates `examples/devscene.config.json` (`package.json` → `scripts`), and it is gate 3a's command. Use `node schemas/validate.mjs validate -s schemas/devscene.config.schema.json -d devscene.config.json`.
- **`task_1_plan.md` — wrong count.** "Task 3 points three tests at the rosters written here": Task 3 targets two.
- **`task_8_plan.md` — `Do not pause for input.` is not listed as kept.** Step 6 carries it for every row; Task 8's rewrite ends at "Then return to step 1", and Task 9's lists for rows `A` and `UR-A` do not name it either. Name it, with the loop-end condition, in the Step 6 bullet.
- **`task_17_plan.md` with `task_5_plan.md` — an empty heading is left uncited.** Task 5 keeps `## Who may cite this` in `agent_return_contract.md` only because `docs/structured-agent-returns.md` cites it, and Task 17 then repoints every one of those citations. After that nothing cites the empty section.
- **Story index, `**Owed after the merge, by hand.**` — one more stale rule.** `.claude/context/plugin.md` says `## The receiving side — the roster that carries the backstop` "also states its exclusions"; Task 10 cuts them. Add the exclusions to the owed list in full.

## Nice to Have
- `task_4_plan.md`: `dispatch_discipline_instructions.md` is named in four of the five bullets with a different instruction each time; one line listing what that file gets would be easier to check.

### Task 2 — Clear the leftovers of earlier branches

**Goal:** Remove the maintainer notes, the citer list and the empty headings that earlier branches left in five plugin files.

**Depends on:** Task 1, which put each fact cut here into `docs/instruction-files.md`.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it.

**How to edit.** Make the edits below and no other. The rest of these files is outside this branch's work: do not read it against the bar.

### Targets

- `plugin/instructions/plan_review_rounds.md`
- `plugin/agents/qa-tester-mobile-mcp.md`
- `plugin/commands/branch-prompt.md`
- `plugin/instructions/dispatch_discipline_instructions.md`
- `plugin/instructions/mode_contract.md`

**Work:**

- [ ] `plan_review_rounds.md`: delete the section `## Who may cite this`, its heading, sentence and list.
- [ ] `qa-tester-mobile-mcp.md`: delete the section whose heading opens `## Tool closure`, with both paragraphs. In `## What it must never do`, make the first bullet ``**Never open a browser.**``, because the rest of it points at the deleted section.
- [ ] `branch-prompt.md`, step 4: cut ``— the conditions restate `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_run_copy_live_var` ``, so that the text reads `which exists when any one of these holds: the derived path …`. Leave the three conditions as they are: the session that checks for a collision needs each one.
- [ ] `dispatch_discipline_instructions.md`: delete the empty last heading `## Activation`.
- [ ] `mode_contract.md`: delete the empty heading `### Sanctioned cross-fork anchors`. Keep the `---` line after it. `docs/instruction-files.md` has a section with the same name, which is the one other files cite.

**Where the cut facts live.** `docs/instruction-files.md`: the list in section 1, the tool closure and the script that `branch-prompt.md` restates in section 10.

**Verification:**

- `git grep -n -F -e '## Activation' -e '### Sanctioned cross-fork anchors' -e '## Tool closure' -e 'the conditions restate' -e 'see the closure above' -- plugin` prints nothing.
- `git grep -n -F '## Who may cite this' -- plugin/instructions/plan_review_rounds.md` prints nothing.
- `git diff HEAD` shows only deletions, the shortened bullet and the shortened clause.

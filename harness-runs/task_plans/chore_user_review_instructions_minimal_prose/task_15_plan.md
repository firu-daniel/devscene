### Task 15 — Correct the developer documents that describe the changed text

**Goal:** Four sentences in `docs/` describe text the plugin tasks removed. Make them true again.

**Depends on:** Task 2, which cut the closing bullet that carried the dispatch policy's pointer; Task 8, which cut the citation that opened the fix-plan fork's resume section; Task 9, which cut the citation of the planning core's Setup step 4; Task 13, which cut the aside naming `Override 2(a)` in **On resume**. Task 1 wrote section 7 of the first document.

### Targets

- `docs/instruction-files.md`
- `docs/flow-graph-walker.md`

**Work:**

- [ ] `docs/instruction-files.md` → `### plugin/instructions/dispatch_discipline_instructions.md`: in the sentence listing the sites where an activating document may carry the pointer, drop `its prohibitions list`.
- [ ] `docs/instruction-files.md` → `### Sanctioned cross-fork anchors`, class (i): in the list of sites that name `Override 2(a)`, remove the entry for `plugin/instructions/user_review_fixes_instructions_autonomous.md`, in **On resume**. In the paragraph on the fix-plan fork's section mirroring the planner's, say only that the two mirror each other and move together.
- [ ] `docs/flow-graph-walker.md` → `### The iteration cap — the graph owns it, the core keeps two descriptions held by a check`: this is a dated decision record, so leave its **Reason.** as written and add a line in the document's own form, `**Changed <today's date> (`chore_user_review_instructions_minimal_prose`).**`, saying that the user-review fix-plan fork no longer cites step 4.
- [ ] Read section 7 of `docs/instruction-files.md` beside the seven `plugin/instructions/user_review_fix*` files as they now stand, and correct a note that no longer matches them.

**Verification:**

- `git grep -n -F -e 'its prohibitions list' -e 'opens by citing it' -- docs/instruction-files.md` prints nothing.
- `git grep -n -F 'Override 2(a)' -- plugin/instructions cli/templates/scripts` prints no file that class (i) leaves out of its list, apart from the two files whose sections the label names.
- Each file and heading the two documents name in the edited passages exists.

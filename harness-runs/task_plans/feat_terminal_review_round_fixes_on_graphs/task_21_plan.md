### Task 21 — Update the maintainer notes on the instruction files

**Goal:** `docs/instruction-files.md` tells a maintainer who runs a round's Phase A now, and which files a change to the fixes reaches.

**Depends on:** Tasks 16 to 19. The flow host implements the fixes of every autonomous round, headless or typed in a terminal, and flips `R1` to `R3`. The fixes fork runs the core's Phases QA, G and D. The core's Phase A and row `UR-A` serve the semi-autonomous fork as steps.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] The section on the mode contract: what the fixes fork runs of its core, and how far `user_review_fix_plan_writing_instructions_autonomous.md` takes a round.
- [ ] The section on the ledger: the flow host keeps a round's ledger until `R3`, the graph-hash bullet names `R0` to `R3`, and the fork flips every entry after it.
- [ ] `### The fixes loop` and the note on the driver's lines: the run driver and the flow host of a typed round run Phase A alike, so a change to how a fix is run is an edit to the unit loop's row, to both copies of `flows/user_review_fixes.graph.json` and to the flow host. The semi-autonomous session still runs it from the core.
- [ ] The notes on the improvement observations and on `next:`: the hand-over call covers planning and fixes, the two early passages are read before the rest of the round under the heading Task 18 gave them, and `next:` names the first open entry after `R3`.
- [ ] The lists of who cites each shared module, where Tasks 16 to 18 added or removed a citation.

**Verification:**

- For each list in section 1, the files it names are the ones a `git grep` for the module finds.
- `git grep -nE "R3|committed fix plan" -- docs/instruction-files.md`: every hit agrees with the facts above.

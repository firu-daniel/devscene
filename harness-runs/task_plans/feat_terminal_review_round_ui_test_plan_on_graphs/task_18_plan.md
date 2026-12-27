### Task 18 — Update the maintainer notes on the instruction files

**Goal:** `docs/instruction-files.md` tells a maintainer who runs a round's QA.0 now, and which files a change to it reaches.

**Depends on:** Tasks 13 to 16. The flow host updates the UI-test plan of every autonomous round, headless or typed in a terminal, and flips `R1` to `RU`. The fixes fork runs the core's QA.1+, Phase G and Phase D. The core's Phase A and QA.0 serve the semi-autonomous fork as steps, and QA.0's block is also the writer's prompt on both autonomous routes.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] The section on the mode contract: what the fixes fork runs of its core, and how far `user_review_fix_plan_writing_instructions_autonomous.md` takes a round.
- [ ] The section on the ledger: the flow host keeps a round's ledger until `RU`, and the fork flips every entry after it.
- [ ] The note that opens **On a headless round, the run driver runs QA.0.**: the flow host of a typed round runs it alike, so a change to that block or its heading is an edit to both copies of the graph on both routes. The semi-autonomous session still runs it from the core. `Override L` now holds only the closing summary's rule.
- [ ] The notes on the improvement observations and on `next:`: the hand-over call covers the planning, the fixes and the update, and `next:` names the first open entry after `RU`.
- [ ] The lists of who cites each shared module, where Tasks 13 to 16 added or removed a citation.

**Verification:**

- For each list in section 1, the files it names are the ones a `git grep` for the module finds.
- `git grep -nE "R3|\bRU\b|QA\.0|implemented fixes" -- docs/instruction-files.md`: every hit agrees with the facts above.

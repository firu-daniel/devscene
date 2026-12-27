### Task 16 — Take the docs phase out of the round's instructions

**Goal:** `user_review_fixes_instructions_autonomous.md` holds the interactive tests and the closing steps after the documentation phase. It describes no step of that phase, and the closing steps still find everything they need, the closing summary included.

**Depends on:** Task 15 for the ledger module: the session flips `R4`, `R5s`, `R5o`, `R5c` and `R5`, resumes at `R4` or at the first open entry after `R5d`, and returns to its calling command when `R5d`, `RG`, `RU` or an earlier entry is the first open one.

**What the session finds after the phase.** `R0` to `R5d` resolved. The round's section in the target list, the documents, the reviews and the registers committed. No uncommitted file of the run's. The phase's answered pairs, whose questions open `Raised by: user_review_docs_survey`. The flow host's notes of what went wrong, which the `observations` call hands over.

**Where this task stops.** `user_review_fixes_instructions_core.md` is not edited: it names no documentation phase. The calling command and the session's part up to the hand-over are Task 17's.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`

**Work:**

- [ ] The opening and the closing list of changes: Phase D runs when the calling command sends the session here after the documentation phase, and starts at the statistics step. The `<docs_root>` row of `## Resolved values` goes, since nothing else reads it.
- [ ] The reroute section, **On resume**: `Raised by: user_review_docs_survey` joins the origins that are the flow host's, whose answers are never read. The sentence that opens *"Before Phase D, never open, quote or summarise a Phase G pair's"* and the one citation of `untrusted_input.md` → `## The markers` stay word for word, because a test holds them.
- [ ] `## Override E` loses its exception, and `## Override H` goes. The other overrides keep their letters.
- [ ] `## Override G`: `R5d` leaves the entries this fork flips and the list of `<entry-id>` values, and Phase D has four closing entries. **Resume-from-ledger.** states the rule above. The completion check still reads `R5d`.
- [ ] `## Override I`: the flow host drove the round until `R5d` was resolved, less the interactive tests, and its entries cover the documentation phase. The session's own are those of the interactive tests and those from the hand-over after `R5d` on. It adds none for the documentation phase and derives none from its files.

**Verification:**

- `git grep -nE "R5d|Override H|docs_root|docs phase|documentation phase" -- plugin/instructions/user_review_fixes_instructions_autonomous.md`: each hit says that the step is not the session's, names what it left, or belongs to the completion check.
- Every heading and override letter other files cite still resolves, but for `Override H`, whose citers are changed by Tasks 19 and 22.
- A binding is stated for every one the core declares.
- Every sentence left in the changed passages tells the session what to do or gives a fact it needs for that.

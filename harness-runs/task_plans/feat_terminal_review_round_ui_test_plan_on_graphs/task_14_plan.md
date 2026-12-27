### Task 14 — Start the round's instructions after the update

**Goal:** `user_review_fixes_instructions_autonomous.md` begins at the interactive tests, describes no step of the UI-test plan update, and still finds everything the later steps need, the closing summary included.

**Depends on:** Task 13 for the ledger module: the session flips from the first entry after `RU` and returns to its calling command when `RU` or an earlier entry is open.

**What the session finds.** `R0` to `RU` resolved. The branch's UI-test plan committed, or no index on disk when the branch renders no UI. A `chore: Add UI-test plan for <branch>` commit after the flip of `R3` when the plan was updated, and none when it was not. Answered pairs of later phases at the top level of `<state_dir>/clarifications/<branch>/`.

**Where this task stops.** `user_review_fixes_instructions_core.md` is not edited: the writer's prompt is cut from its `### QA.0`, and the semi-autonomous flow runs that step. Its QA.1+ already reads "no UI" from `RU` `[x]` with no index on disk.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`

**Work:**

- [ ] The opening: the fork runs the core's Phase QA from **QA.1+**, then **G → D**. Phase A and QA.0 are the flow host's: run no part of either. The closing list of changes says the same.
- [ ] The bindings: `<ask>` stays bound, since the core declares it, but nothing the session runs raises it. The commit call's list of its calls loses Override L. In **On resume**, running QA.0 again goes, and `Raised by: user_review_ui_test_plan` moves to the origins that are the flow host's, whose answers are never read. The sentence that forbids opening a Phase G answer and the one citation of `untrusted_input.md` → `## The markers` stay word for word.
- [ ] `## Override G`: the flip of `RU` goes, and the flips start at `R4`, whose `no_ui` arm is read from disk. The dispatch-additions record of Phase QA comes before the `R4` flip; with `R4` `[-]` the phase dispatched nothing and owes none. When the first open entry is `RU` or earlier, run nothing and return to the calling command. The completion check still reads `R1` to `RU`.
- [ ] `## Override L` keeps its letter and its rule for the closing summary's UI-test plan bullet. Its trigger, its commit call and its exit codes go. The number of tests is the count of entries in the index, since no session holds the writer's return.
- [ ] `## Override I`: the hand-off is now after `RU`, and the session adds no entry for anything before it. The four exceptions derived from committed files stay as they are.

**Verification:**

- Every override the core's QA.1+ to Phase D need is still there, and each cited heading exists. A binding is stated for every one the core declares.
- `git grep -nE "QA\.0|\bRU\b|Override L" -- plugin/instructions/user_review_fixes_instructions_autonomous.md`: each hit says that the step is not the session's, or names what it left.
- Every sentence left in the changed passages tells the session what to do or gives a fact it needs for that.

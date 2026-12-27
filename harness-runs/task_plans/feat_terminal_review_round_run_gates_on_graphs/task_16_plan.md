### Task 16 — Take the gates out of the round's instructions

**Goal:** `user_review_fixes_instructions_autonomous.md` holds two parts, the interactive tests and Phase D, with the flow host's gates between them. It describes no step of the gates, and Phase D still finds everything it needs, the closing summary included.

**Depends on:** Task 15 for the ledger module: the session resumes at `R4` or at the first open entry after `RG`, and returns to its calling command when `RG`, `RU` or an earlier entry is the first open one. Task 13: the suite `cli/test/run-gates-park-answer.test.mjs` accepts a fork that binds `<park_answer_lookup>` to `none` and names no Phase G origin, and still demands the sentence that opens *"Before Phase D, never open, quote or summarise a Phase G pair's"* word for word.

**What the session finds after the gates.** `R0` to `RG` resolved. The committed test fix plans of every failed gate round of this round's `<gate_key>`, with their findings folders and the reviews of their fixes. One commit per test fix, its subject opening `fix: Test fix <K>`. The gates' answered pairs, whose questions open `Raised by: user_review_run_gates`.

**Where this task stops.** `user_review_fixes_instructions_core.md` is not edited: the semi-autonomous flow runs its Phase G. The calling command and the session's part up to the hand-over are Task 17's.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`

**Work:**

- [ ] The opening and the closing list of changes: the fork runs the core's Phase QA from **QA.1+**, then returns to the calling command once `R4` is flipped; it runs Phase D when the command sends it there again after the gates. Phase A, QA.0 and Phase G are the flow host's: run no part of them. A second entry in the same session does not run the core's `## Setup` again.
- [ ] The bindings: `<park_answer_lookup>` is `none`. In the reroute section **The Phase G answer lookup.** goes, and `Raised by: user_review_run_gates` joins the origins that are the flow host's, whose answers are never read. The required no-read sentence and the one citation of `untrusted_input.md` → `## The markers` stay word for word. The commit call's list of its calls loses row `G.4` and the G.3 plan commit.
- [ ] `## Override G`: the flip of `RG` goes. After the flip of `R4` is committed, return to the calling command at once, ask nothing and start no gate. Where Phase QA halts with `R4` open, end and do not return. When the first open entry is `RG`, or `RU` or an earlier one, run nothing and return to the calling command. The completion check still reads `RG`.
- [ ] `## Override I`: the flow host's entries now cover the gates too. The session's own are those of the interactive tests and those from the hand-over after `RG` on; it adds none for the gates, a `note:` line of the flow host's calls included. The facts the flow host makes no entry for are still derived from committed files, and three of the gates' join them: a test fix closed without a fix, a test fix's index-only commit, and a test fix plan or test fix with three or more failed reviews. A test fix's commit is told from a fix's of the same number by its subject and by the index it changes.
- [ ] `## Override M`: the closing message no longer names gate runs this session saw go uncollected, and the fallback arm leaves that clause of the core's **Run gates** bullet out. The bullet's other figures, the assumptions of the test fixes and the statistics rule stay.

**Verification:**

- Every override the core's QA.1+ and Phase D need is still there, and each cited heading exists. A binding is stated for every one the core declares.
- `git grep -nE "Phase G|G\.[0-5]|\bRG\b|run-test-suite" -- plugin/instructions/user_review_fixes_instructions_autonomous.md`: each hit says that the step is not the session's, or names what it left.
- Every sentence left in the changed passages tells the session what to do or gives a fact it needs for that.

**Deviations from plan:**

- The second verification command, run as written, printed no line for `RG`, because this machine's `git grep -E` does not take `\b` as a word boundary. `git grep -nw "RG"` over the same file covered those hits.
- The paragraph **On resume** told the session to continue the interactive tests on every resume. It now points at `## Override G` → **Resume-from-ledger.**, because a resume after the gates starts at Phase D.
- `## Override I` also names `<test_fix_review_folder>`, where the failed reviews of a test fix plan are, and has the session name a test fix `Test fix <K>` with its gate round, because its commit's body line reads `Finding <K>` like a fix's.
- `cli/test/run-gates-park-answer.test.mjs`, which reads this file, was not run: this unit does not edit it and it is no tree guard. That it accepts the file rests on reading: the lookup row holds `none`, and the no-read sentence is unchanged. The Run gates phase runs it.

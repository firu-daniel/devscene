### Task 19 — Cut the round's fork down to the interactive tests

**Goal:** `user_review_fixes_instructions_autonomous.md` holds the interactive tests with their fixes, their notes, a report for the user, and the flip of `R4`. It describes no step after that.

**Depends on:** Task 4: the flow host takes every step after `R4`. Task 18: the session shows the user, at the round's end, the whole file `<state_dir>/scratch/session_report/<branch>/user_review_<n>.md`.

**The form to follow** is `plugin/instructions/plan_orchestration_instructions_autonomous.md`, the task run's fork, which is its core's Phase E alone.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/instructions/user_review_fixes_instructions_core.md`

**Work:**

- [ ] Overrides J, K, L and M and `## Done summary` go. `## Override G` flips `R4` alone, and resumes at `R4` or returns to the calling command. The opening, the reroute section, `<commit_call>`'s list of commits, the hard boundary and `## What this file does NOT redefine` say the same. `<next_step_note>` is `none`; every other binding the core declares keeps its row.
- [ ] `## Override I` keeps its notes. It takes over from Override M the rule that finds `<ledger_hash>`, **The round's ledger commit.**, since its own derivations use it.
- [ ] A new step before the flip of `R4`, after the notes: write to the report file what only this session knows and the user is told at the end. That is each blocked test with its cause, `liveness unverified` with its reason, that the dev server is torn down, and each assumption made under the ask-vs-assume policy that no fix's detail file records. Nothing to tell: write no file. A later session of the same round adds to the file and corrects what is no longer true. It is never committed, and a failure to write it stops nothing.
- [ ] In the reroute section, an answered pair is read only when its origin names Phase `QA`; the list of the flow host's origins gains the digest's and the completion's, whose pairs the fork now treats like the others. The sentence that opens *"Before Phase D, never open, quote or summarise a Phase G pair's"* and the one citation of `untrusted_input.md` → `## The markers` stay word for word, because tests hold them.
- [ ] The core's `### D.2 Done summary`: remove what only a fork with a ledger used, in the bullets on the UI-test plan, QA, the branch statistics and the dispositioned items. D.1's heading and fenced block stay byte for byte, because a graph names them.

**Verification:**

- `git grep -nE "Override [JKLM]|R5|run-summary\.sh|fallback arm|completion check" -- plugin/instructions/user_review_fixes_instructions_autonomous.md`: no hit gives the session a step after `R4`.
- A session at `R4` finds everything it does there: the tests, their fixes and reviews, the dispatch-additions record, the notes, the report, the flip, STOP, PAUSE and an overload.
- `user_review_fixes_instructions_semi_autonomous.md` needs no change: every bullet of D.2 still has a source its session can reach.
- Every sentence left tells the session what to do or gives a fact it needs for that.

**Deviations from plan:**

- **Assumption:** the report is also written before a halt or a pause that ends the session, not only before the flip of `R4`; otherwise a session that stops early would lose what only it knows, and no later session would find a file to add to. Reversible: one line in the fork's `## The report for the user`.
- **Assumption:** where `<ledger_hash>` cannot be found, the session adds none of the entries derived from it and goes on; Override M's wording for that case spoke of summary bullets, which are gone. Reversible: one sentence in `## Override I`.
- The core's D.1 now points at the "second arm" of D.2's **Branch statistics** bullet, because that bullet lost an arm. D.1's heading and fenced block are unchanged.
- `devscene-flow-host/tests/ui_test_plan_drive_run.py` still cites the removed `## Override L` in its docstring. It lies outside this layer, and no later task's file names it.

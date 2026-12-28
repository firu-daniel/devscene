### Task 17 — Take the two steps out of the round's instructions

**Goal:** `user_review_fixes_instructions_autonomous.md` holds the interactive tests, with a notes file for what went wrong in them, and the closing steps after the observations. It describes no part of the statistics or the observations step, and the digest, the completion check and the closing summary still find everything they need.

**Depends on:** Task 5: the flow host runs both steps and hands over at the first open entry after `R5o`. Task 1: it takes over the session's notes from `<state_dir>/scratch/session_observations/<branch>/user_review_<n>.md` and removes the file.

**What the session finds after the hand-over.** `R0` to `R5o` resolved. The statistics committed as `chore: Update branch statistics for <branch>`, or none. The observations committed. No uncommitted file of the run's.

**What the flow host derives by itself from the round's committed files:** a unit with three or more reviews among the fix plan, the fixes, the test fix plans and the test fixes; three or more failed gate rounds; a phase or reviewer that changed nothing; index-only commits; units closed without a fix. None of these covers the interactive tests, so the session derives those.

**The form to follow** for the notes is `## Override I` of `plugin/instructions/plan_orchestration_instructions_autonomous.md`, the task run's.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/instructions/user_review_fixes_instructions_core.md`

**Work:**

- [ ] The opening, the reroute section and `## Override G`: Phase D runs from the first open entry after `R5o`, starting at the digest. The session flips `R4`, `R5c` and `R5`. It resumes at `R4` or after `R5o`, and returns to its calling command when `R5o` or an earlier entry but `R4` is the first open one. Pairs raised by `user_review_branch_statistics` and `user_review_improvement_observations` join the flow host's. Phase D owes no dispatch-additions record, because its session dispatches no agent there. The sentence that opens *"Before Phase D, never open, quote or summarise a Phase G pair's"* and the one citation of `untrusted_input.md` → `## The markers` stay word for word, because tests hold them.
- [ ] `## Override I` becomes the notes of the interactive tests: the file above with `<n>` from the ledger's first line, how to add an entry, noting a problem when it is met, and what to add from committed files before the flip of `R4`. That is, of this round's QA rounds alone: three or more rounds, with the new or raised-again split; three or more layer reviews of one fix; a reviewer that changed nothing in any of them; findings raised by two reviewers alike or in three units; index-only commits; and findings closed without a fix. Everything else of the old override goes.
- [ ] `## Override D` goes. What the closing summary needs moves into **The fallback arm** of `## Override M`: how to find `<ledger_hash>`, the bullets on the branch statistics and on the observations as a session that did not run the steps fills them, and the dispositioned items, read from this round's commits by the module's `## Dispositioned units — an entry per unit closed without a fix`. `## Override J` takes `<ledger_hash>` from there. The closing message no longer names a cause the session holds for the two steps, but the flow host's `note:` lines about them.
- [ ] The core: in D.1, the sentence about a flow that keeps a ledger goes, since only the flow host dispatches there in such a flow; the heading and the fenced block stay byte for byte, because the graph's `promptSource` names them. In D.2, arm **(a)** of the dispositioned bullet reads: where the driving fork states a rule for this bullet, that rule.
- [ ] `## What this file does NOT redefine`: the list of changes, and the overrides that remain with their letters.

**Verification:**

- `git grep -nE "Override D|R5s|R5o|flow-walker\.sh observations|statistics-update" -- plugin/instructions/user_review_fixes_instructions_autonomous.md`: each hit says the step is not the session's, or reads what it left.
- A session that reads both files knows what to do for every ledger entry that can be the first open one, and every bullet of the fallback summary has a source it can reach.
- A binding is stated for every one the core declares. The semi-autonomous fork needs no change: its session still runs D.1.
- Every sentence left tells the session what to do or gives a fact it needs for that.

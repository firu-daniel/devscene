### Task 17 — Record the decisions

**Goal:** `docs/flow-graph-walker.md` records, in a new dated section, why a typed round's checks work as they do and which earlier statements that replaces.

**Depends on:** Tasks 1 to 9 for the behaviour and the suites, and Tasks 10 to 16 for the texts.

**The form to follow** is the file's last section, `### A user-review round's end typed in a terminal`: one dated decision paragraph, bullets each with **Reason** and **Cost**, what it supersedes, that no graph file changed, **Not yet run.**, and the suites that hold it. Older sections keep their text.

### Targets

- `docs/flow-graph-walker.md`

**Work:**

- [ ] The new section for `feat_terminal_review_round_end_of_run_checks`, dated on the day it is written, with these decisions:
  - the call that ends the last closing step goes on to the checks, through the code a headless round and a typed task run use, with no fallback and no setting;
  - the round is at work until its checks have passed, by a record both routes write, keyed on the ledger's first line because a screened answer changes the ledger. Cost: a check that cannot pass holds the next round up, and a checkout without the record does not wait;
  - the record says *owed* before the last commit, so a kill right after that commit loses nothing;
  - a waiting review file that is uncommitted counts as the user's change, so a due fix asks about it. Reason: a fix may rewrite it, and it would then be committed with the fixes;
  - an older run's record of a cut-short fix is dropped at a typed round's end. Cost: that fix's leftovers are then asked about as the user's;
  - a call that only finishes an interrupted round's checks does not say that the round was already finished, unlike a task run's, which stays as it is.
- [ ] What it supersedes, for a round typed in a terminal, naming section and bullet: in `### A user-review round's end typed in a terminal`, that the round stays at work only until `R5` and its push and walk are settled, and the sentence *"No end-of-run check follows such a round."* under **What stays.**, with the two items of its list that say a typed round gets none; and each earlier section on a typed round that says it gets no checks, among them the bullet on the hand-over after `R5o` in `### A user-review round's statistics and observations typed in a terminal`. Find them with the first grep below.
- [ ] What stays: the interactive tests are the session's, a headless round goes by the newest review file, and no graph file changed.
- [ ] **Not yet run.**: what only a real session can show, such as the notes on the fixes shown at the end and a question of the checks answered in a real checkout. Then the suites that hold the rest.

**Verification:**

- `git grep -nE "no end-of-run check|gets none|without the checks" -- docs/flow-graph-walker.md`: every hit that speaks of a typed round is named in the new section's list.
- `git diff` of the file shows added lines only.
- Every suite and function the section names exists.

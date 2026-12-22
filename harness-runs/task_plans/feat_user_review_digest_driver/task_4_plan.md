### Task 4 — Skip the round's digest step when `R5c` is resolved, and report the driver's blocks in the Done summary

**Goal:** An engine session that finds the round's digest entry `R5c` resolved writes no digest and goes on at the completion check, its Done summary says how many clarifications the driver digested in this round, and no session hands the digest row's own answered park to an agent.

**Depends on:** Task 3, whose module section names `R5c` and sends a session that skipped the step to its fork's Override for the Done-summary bullet.

**Background for the implementer, not text for the files.** The driver's blocks are headed exactly `## question_<n>`; an engine session's carry ` — ` and a problem statement after the number. Blocks are only ever appended. The round's own ledger write is the newest `chore: Add flow-progress ledger for <branch>` commit, which Override I's counting rule already uses. The driver raises a park of the new row as `user_review_clarification_digest tick` (or `write`, `commit`), and only the driver uses its answer.

**What must not change.** With `R5c` open, which includes every round with `execution.scriptDrivenPlanning` off, the session runs the step as it does today. `plugin/instructions/plan_orchestration_instructions_autonomous.md` is not edited.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] **Override J's opening.** Directly under its heading, in the form of Override I's opening in the same file: *"**Skip this override whole when the ledger's `R5c` is already resolved**, except its **D.2 Done summary.** rule: go on to Override G's `R5` completion check. With `R5c` open, everything below applies."*
- [ ] **Override J, D.2 Done summary.** Keep the present rule for a session that ran the step. Add the rule for a session that skipped this override, as numbered steps in the form of Override I's:
  1. take `<ledger_hash>` as Override I's **D.2 Done summary.** step 1 does;
  2. read `git show HEAD:<state_dir>/clarification_digests/<branch>.md` and `git show <ledger_hash>:<state_dir>/clarification_digests/<branch>.md`, and in each count the lines that are exactly `## question_<n>` with nothing after the number, leaving out quoted text as `${CLAUDE_PLUGIN_ROOT}/instructions/clarification_digest_instructions.md` → `## The entry format` → **The heading is the key.** defines it; a commit that does not hold the file counts 0;
  3. `<N>` is the first count less the second; leave the bullet out when `<N>` is 0.
- [ ] **On resume.** In ``### `<escalate>` / `<ask>` — the park-and-yield clarification reroute``, the list of `Raised by:` origins never appended to a dispatch gains `Raised by: user_review_clarification_digest` as its last item.
- [ ] **The fix-plan fork.** In the bullet opening *"Never append a pair of any other `user_review_fix_planning` origin"*, add `user_review_clarification_digest` to the listed origins.

**Verification:**

- `git grep -n "user_review_clarification_digest" -- plugin/instructions` prints one line in each target.
- `git grep -n "Skip this override whole" -- plugin/instructions/user_review_fixes_instructions_autonomous.md` prints Override I's line and Override J's.
- Walk the counting rule by hand on three cases: a round whose driver added two blocks, one of them quoting a line `## question_9`, gives 2; a round whose digest an earlier engine session wrote gives 0 and no bullet; a branch with no digest gives 0 and no bullet.
- The tree guards whose `covers` in `devscene.config.json` → `treeGuards` match the targets pass, each through `npm test --workspace cli -- <its test value>`.

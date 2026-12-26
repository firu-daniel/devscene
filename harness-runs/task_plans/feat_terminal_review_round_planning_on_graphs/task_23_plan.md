### Task 23 — Give the fixes half what it needs after the flow host's planning

**Goal:** `user_review_fixes_instructions_autonomous.md` finds everything itself after the hand-off, on a fresh round, on a resumed one and on one with nothing to fix, and records the planning's observations once.

**Depends on:**

- Task 22 for the ledger module's text.
- Task 10 and Task 18: `bash <MAIN_REPO>/<scripts_dir>/flow-walker.sh observations --branch <branch>`, which writes the planning's entries into the branch's observations file, commits nothing, and prints `observations: <n> added to <path>` or `observations: none`.

**What the session finds.** The active round's ledger with `R0` to `R2` resolved, the committed fix plan, and the answered questions of later phases at the top level of `<state_dir>/clarifications/<branch>/`.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/instructions/improvement_observations_instructions.md`

**Work:**

- [ ] The path placeholders: `<fix_plan_path>` and `<fix_finding_dir>` come from the round in the ledger's first line, `(engine: user_review, round <n>)`: no suffix for round 1, `_<n>` above it. The calling command passes them by the same rule, so a session that resumes here reaches the same files.
- [ ] The reroute section, **On resume**: a pair whose question names a `user_review_fix_planning` or a `user_review_setup` origin is the flow host's and is never read. The sentence that forbids opening a Phase G answer stays word for word.
- [ ] `## Override G`: a round with an empty readiness list flips `R3` at once and goes on, as today. When the first open entry is before `R3`, run nothing and return to the calling command.
- [ ] `## Override I`: first call the verb, once, as one plain command, and only while `R5o` is open. Entries it added count as a changed file, so the step is not skipped when the session itself observed nothing. The session adds no entry for anything that happened before the hand-off, a `note:` line of the planning calls included. **Rework after resume** counts from the hand-off on. The fix plan's own round count stays a trip-wire of this step, since the flow host makes none. A verb that fails is logged with its line, and the step goes on.
- [ ] `improvement_observations_instructions.md`: the rule on a driver's sections covers a round whose planning the flow host drove in a terminal, and says that the verb's sections are left as they are. **D.2 Done summary.** counts the entries the verb added with the session's own.

**Verification:**

- `git grep -n "user_review_fix_plan_writing_instructions_autonomous" -- plugin/instructions/user_review_fixes_instructions_autonomous.md` has no hit.
- Every override the core's Phases A to D need is still there, and each cited section exists.
- The supervised and semi-autonomous fixes files need no change: neither reads a ledger or an observations file.

**Deviations from plan:**

- **Assumption:** the skip test of the observations step now asks whether the intake file is on disk, where it asked whether it is tracked, in both files. A session cut between the verb and the commit leaves the entries in an untracked file, and a second call then prints `observations: none`, so the old test would have dropped them. Reversible: one condition in each file.
- `claude plugin validate --strict plugin` was refused by the permission layer and did not run. That the manifest still validates rests on reading: this task changes two instruction files and no manifest or frontmatter.

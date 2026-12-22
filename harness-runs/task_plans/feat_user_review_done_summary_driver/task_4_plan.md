### Task 4 — Keep the completion park's answer from every agent, and describe the finished round in the flow document

**Goal:** No engine session hands an answered park of the round's completion row to an agent, and the plugin's flow document says that the run driver finishes a round and when an engine session still does.

**Background for the implementer, not text for the instruction files.** The driver walks `flows/user_review_run_complete.graph.json` after the round's digest. A failed completion check parks, raised by `user_review_run_complete check`. The remedy can be to reopen an entry the driver does not run (`R4`, `R5d`), so the next launch can hand off to an engine session while that answered pair is still at the top level. Only the driver uses the answer.

**What must not change.** `## Override M` of the fixes fork, Override G's `R5` rule and `plugin/instructions/autonomous_pause_and_ledger.md` stay as they are: a session that reaches `R5` itself (the setting off, or a round it took over at `R4`, `RG` or `R5d`) finishes the round as today, and a session started by the driver always finds `R5` `[ ]`, so neither file needs to say that the driver can tick it.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] **The fixes fork.** In ``### `<escalate>` / `<ask>` — the park-and-yield clarification reroute`` → **On resume**, the list of `Raised by:` origins never appended to a dispatch gains `Raised by: user_review_run_complete` as its last item.
- [ ] **The fix-plan fork.** In the bullet opening *"Never append a pair of any other `user_review_fix_planning` origin"*, add `user_review_run_complete` to the listed origins.
- [ ] **`AUTONOMOUS_FLOW.md`, the *"Unattended hands-on-review entry point"* row.** After the `user_review_clarification_digest` walk, add: then walks `flows/user_review_run_complete.graph.json`, which runs the completion check and commits the round's section of the run summary with `R5` ticked, or ticks `R5` alone when the section could not be written or committed, a failed check parking the round; then runs the configured end-of-run checks, and no engine session starts. The clause on where the engine session starts then says that it starts only where the driver leaves an entry open: at `R4` or `R5d` while that is open, or at `RG`, running the round's Run gates from G.0, when the gate launcher answered `in-session`; it then finishes the round, without the end-of-run checks.
- [ ] **`AUTONOMOUS_FLOW.md`, the closing phase paragraph.** The sentence *"Each autonomous user-review round adds its own section to that file: the engine session writes it through the same script …"* says that on the opt-in script-driven path the run driver writes it and commits it with `R5` ticked, and that otherwise the engine session does, as `Override M` states.

**Verification:**

- `git grep -n "user_review_run_complete" -- plugin/instructions` prints one line in each of the two forks and no other.
- `git grep -n "user_review_run_complete" -- plugin/docs/AUTONOMOUS_FLOW.md` prints one line.
- `git diff` on the two instruction files changes one line in each and no heading.

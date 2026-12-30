### Task 10 — Stop warnings about the user's files and hand every return back

**Goal:** In a task run and a user-review round typed in a terminal, an implementer no longer warns that the commit will take a file the user changed, and the session hands every return back without stopping to ask the user about it.

**What went wrong.** `layer-implementer` reads `unit_loop_core.md` for its test-run rule. Two bullets there say that the commit step stages every changed path. It returned `implemented` with a flag saying so about the user's own file. In a run the flow host drives that is false, because its commit leaves the user's uncommitted files out. The session then asked the user whether to go on, in a question no file records, and the round stood still.

**What stays.** The flow host's own questions about the user's changes come as `action: ask`, and are still asked. A flow whose session runs the unit loop itself still stages every changed path.

**No test is owed:** only agents' instructions change here.

> Assumption: the implementer leaves such a flag out in every flow, because its prompt does not say which flow started it. It is reversible, and in a flow whose session commits, the session reads the working tree itself.

### Targets

- `plugin/agents/layer-implementer.md`
- `plugin/instructions/unit_loop_core.md`
- `plugin/instructions/terminal_walk.md`
- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/user_review_fixes_instructions_core.md`

**Work:**

- [ ] `layer-implementer.md` → **How you edit, in every mode.**: one bullet. Leave uncommitted changes this unit did not make as they are, and work around them where the unit edits the same file. Never return a flag or a `blocker` because the commit could take them: which files a commit takes is not the implementer's to judge.
- [ ] `unit_loop_core.md` → `#### Row A` and `#### Row UR-A — user-review fix items`, **Commit staging.**: limit *stages every changed path* to the commit a session makes at step 5, in the same words in both bullets, so that it does not read as a statement about a commit the flow host makes.
- [ ] `terminal_walk.md`: in **`action: dispatch`**, after step 3, say that a warning, a flag or a question inside a result is for the flow host, and that the session runs `then:` without stopping or asking the user, whatever the result says. In `## The bounds`, say that until `action: done` the session asks the user something only on `action: ask`.
- [ ] `plan_orchestration_instructions_core.md` → `### D.2 Done summary` and `user_review_fixes_instructions_core.md`, the QA bullet of each: `X` counts only findings this run fixed, never one closed without a fix or one whose change the user made by hand. Same words in both, and the quoted forms stay as they are.

**Verification:**

- `git grep -n "stages every changed path" -- plugin` prints only lines that name the session's own commit.
- Reading `terminal_walk.md` alone, a result that is `implemented` with a flag leads to `then:`, and an `action: ask` still shows the question and waits.
- Every heading and bold label of the five files is unchanged.

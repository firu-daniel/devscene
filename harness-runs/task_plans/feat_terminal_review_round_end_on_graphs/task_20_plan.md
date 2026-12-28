### Task 20 — Remove the digest's instruction module

**Goal:** `plugin/instructions/clarification_digest_instructions.md` is gone, and no plugin file but the flow documents of Task 22 names it.

**Depends on:**

- Task 13: the flow host owns the digest's form, and no check reads the module.
- Task 17: the two corpus checks accept the tree without the module.
- Task 19: no fork activates it.

### Targets

- `plugin/instructions/clarification_digest_instructions.md` (deleted)
- `plugin/commands/branch-answer.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] Delete the module.
- [ ] `branch-answer.md`: the sentence that the exchange is digested with the ruling quoted verbatim stays. Its citation goes.
- [ ] `task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format (canonical, single source of truth)`: the citation goes. The flow host drives all of a user-review round but the interactive tests; its pairs of the digest and of the completion are the flow host's to read; and a session reads only a Phase `QA` pair.

**Verification:**

- `git grep -n "clarification_digest_instructions" -- plugin`: hits only in `plugin/docs/`, which Task 22 edits.
- The headings of the clarification channel's section are unchanged.

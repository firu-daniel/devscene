### 3. Cut the reason behind "Never call the run copy's own copy of the wrapper"

**File:** `plugin/instructions/user_review_fixes_instructions_autonomous.md` and `plugin/instructions/plan_orchestration_instructions_autonomous.md`, in each ``### `<commit_call>` — the main checkout's wrapper, with `--push` `` — "It runs inside the sandbox and cannot move the branch."
**Class:** Broken contract
**Failure:** If the unattended orchestrator loads either fork, then it reads "It runs inside the sandbox and cannot move the branch.", which changes nothing it does.

This branch turned the bullet into a direct instruction, then kept the argument for it as a second sentence. The instruction has no exception, so the reason changes no action. It also has an owner: `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.6 How to flip / create — direct `commit-on-branch.sh`, never a bare `git commit`` says "never the run copy's own, which runs inside the sandbox and cannot move the branch". The next bullet in both forks already sends the reader to that section. The plan's table of kept text (`task_3_plan.md`) names a reader for the two bullets below this one and none for this sentence.

**Fix:** in both files, replace

```markdown
- **Never call the run copy's own copy of the wrapper.** It runs inside the sandbox and cannot move the branch.
```

with

```markdown
- **Never call the run copy's own copy of the wrapper.**
```

- [ ] Make the same edit in both files, so the shared block stays identical.
- [ ] Do not edit `plugin/instructions/autonomous_pause_and_ledger.md`.

**Verification:** `git grep -n 'cannot move the branch' -- plugin/instructions` prints only the line in `autonomous_pause_and_ledger.md`.

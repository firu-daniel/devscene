### 1. Two instruction modules tell a user-review round's session who closes a task run, and name the wrong actor

**File:** `plugin/instructions/clarification_digest_instructions.md` (`## The script-driven path — what the run driver writes`) — "On every task run, one typed in a terminal included, the run driver runs this step"; and `plugin/instructions/improvement_observations_instructions.md` (`## The script-driven path — what the run driver writes`) — "On every task run, one typed in a terminal included, and on a user-review-fix round"
**Class:** Broken contract
**Failure:** If a user-review-fix round's session loads `clarification_digest_instructions.md`, then it reads "On every task run, one typed in a terminal included, the run driver runs this step and resolves `Dc`; the run's session never does.", which changes nothing it does.

This branch removed the task fork's `Override J`, so the only session that activates the digest module is a user-review-fix round's. Its ledger has no `Dc`, and what it does is decided by `R5c` in the next paragraph. The sentence the branch wrote about task runs is therefore a description of another flow in an instruction file. It is also false for a run typed in a terminal: the flow host runs that step inside the `flow-walker.sh` call, and no run driver takes part.

The intake module has the same defect in a milder form. A round's session does need to recognise the sections and the closing label a task run left in the shared file, so that part stays. But the branch extended the sentence to runs typed in a terminal, where "adds to it while it drives, and commits it when each drive ends" is false: there the file is not written before the observations step. And "the driver alone writes under it" states as a description what the reader has to be told as an instruction.

**Fix:**

1. In `plugin/instructions/clarification_digest_instructions.md`, replace the whole paragraph

   ```markdown
   On every task run, one typed in a terminal included, the run driver runs this step and resolves `Dc`; the run's session never does. On a user-review-fix round the run driver started, the driver can run this step itself and resolve `R5c`.
   ```

   with

   ```markdown
   On a user-review-fix round the run driver started, the driver can run this step itself and resolve `R5c`.
   ```

2. In `plugin/instructions/improvement_observations_instructions.md`, replace the whole paragraph that opens "On every task run, one typed in a terminal included, and on a user-review-fix round" with

   ```markdown
   The intake file may already hold sections no session wrote, from the branch's task run or from a user-review-fix round the run driver started. Each is headed `# Run driver — <UTC ISO-8601 time>`. The closing label `# Task run (Phase D)` comes after a task run's last one: never write under that label.
   ```

Change nothing else in either section: the headings are cited from other files, and the paragraphs on `R5c` and `R5o`, with their two bullets each, stay as they are.

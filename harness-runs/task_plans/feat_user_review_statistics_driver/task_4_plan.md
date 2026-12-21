### Task 4 — Give a round five closing entries in the canonical ledger document

**Goal:** Make `plugin/instructions/autonomous_pause_and_ledger.md` the one place that defines a user-review round's five closing entries: their ids and text, what resolves each one, which are seeded `[-]`, who flips them and how, how a resume treats them, and what the completion check covers.

**Where this task stops.** It names no step's procedure. Task 5 changes the user-review core's Phase D, Task 6 the autonomous user-review fork's overrides, and Task 7 the two shared step modules. Each cites this document. Task 8 copies the round's template block into the flow host byte for byte. The task engine's template block and its `Dd`, `Ds`, `Do`, `Dc` and `D` keep their text.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] **The template** (`### 1.3 Templates`, the **User-review engine** block). Replace the one `R5.` line with these five, after `RG.`, keeping the block's single space after each id:

  ```
  - [ ] R5d. Docs phase resolved (docs committed, nothing to write, or failed with the cause logged)
  - [ ] R5s. Post-user-review statistics resolved (committed & pushed, or none written with the cause logged)
  - [ ] R5o. Improvement observations resolved (committed & pushed, none to write, or failed with the cause logged)
  - [ ] R5c. Clarification digest resolved (committed & pushed, nothing to digest, or failed with the cause logged)
  - [ ] R5. Round complete (completion check passed; the Done summary follows)
  ```

- [ ] **What resolves them, and the `[-]` seeding** (§1.2, §1.3).
  - §1.2's bullet for the task engine's Phase D entries before `D` becomes one bullet for each engine's closing entries before its terminal one: `Dd`, `Ds`, `Do`, `Dc`, and `R5d`, `R5s`, `R5o`, `R5c`. Its rule stands as written: the step wrote and committed its artifact, had nothing to write, or failed and logged why; a failed one is resolved and never retried.
  - The `[-]`-eligible list gains `R5d`.
  - Item 4 of *"Which switch reaches which entry"* becomes `phases.docs` → `Dd` in the task-engine template and `R5d` in the user-review-engine one. Drop the clause saying the round's docs phase has no entry of its own.
- [ ] **Creation and re-seed** (§1.4). A round's create and re-seed seed `R5d` `[-]` when `phases.docs` is `false`, beside the existing `RU` and `R4` rules. In **A round the run driver started**: `R5s` is `[x]` when the driver updated the round's statistics, and is otherwise `[ ]`, flipped by the session's own Phase D, in the same form as the existing `RG` sentence.
- [ ] **Who flips, and the form** (§1.5, §1.6).
  - The table's fixes-fork row reads `R3–R5`, `RU`, `RG`, `R5d`, `R5s`, `R5o` and `R5c` included.
  - The run-driver sentence adds that it flips `R5s` when it updated the round's branch statistics.
  - §1.6's paragraph opening *"Of the task engine's Phase D steps"* covers both engines' closing steps. A step that commits an artifact rides on that commit; a step that wrote nothing, or whose commit was refused, flips alone; and so does every docs entry a fork flips (`Dd`, `R5d`), because the docs phase's commits are its own.
- [ ] **Resume and the completion check** (§1.7, §1.8).
  - §1.7 step 3's step-by-step rule holds inside either engine's closing phase: start at its first `[ ]` closing entry and run no resolved step again.
  - In §1.8's **When.**, add the user-review engine: the check runs when `R5` is the only closing entry still `[ ]`, and covers `R5d`, `R5s`, `R5o` and `R5c` with every other entry of the round. Keep the predicate, the fail arm and the remedy as they are. Leave §1.7's **The Run gates entries.** paragraph alone: the task prompt rules out a migration, and `R5.` stays the round's terminal id.

**Verification:**

- The task-engine template block is unchanged: `git diff` shows no edited line inside it.
- Each new template line matches `^- \[ \] [A-Za-z0-9.]+\.\s`, the form every ledger reader parses.
- `grep -n -e "whose docs" -e "fixes fork |" plugin/instructions/autonomous_pause_and_ledger.md` shows no line saying the round's docs phase has no entry, and shows the fixes-fork row naming the four new ids.
- What resolves a closing entry is stated once, in §1.2, and §1.5, §1.7 and §1.8 point to it rather than restating it.

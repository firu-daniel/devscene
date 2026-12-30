### Task 20 — Take the session's fixes out of the shared modules

**Goal:** Remove from three shared instruction modules what they tell the session that has a failed test round's findings fixed, the last session of an autonomous flow that dispatched, committed and paused by itself.

**Depends on:** Task 19, after which no command sends a session to the fixes fork.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/dispatch_discipline_instructions.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] `autonomous_pause_and_ledger.md`: its remaining readers want the ledger's shape (the cores' citations of `### 1.3`, and the flow host's tests, which parse the templates), how the current phase is read off it (`plugin/commands/branch-status.md` cites `### 1.7 Resume-from-ledger (every fork, on every (re-)entry)`), the wrapper rules of §1.6 (cited by the conventions documents; a check matches its rule on calling each wrapper once, alone literally) and what the three pause files are.
  - Remove the steps only a dispatching session followed: `### 2.2` to `### 2.5`, the bullet of `## 3` on dispatch counts, and in `### 1.7` the paragraph on a user-review round's session and step 5 on the pause note.
  - `### 1.7` keeps its heading byte for byte and its rules on which entry is the resume point and which are skipped.
  - `## 2` keeps the file table and says who writes each file today, the flow host or the run driver, and that the user deletes `PAUSE`.
  - Leave `### 1.1` to `### 1.6` and every heading and template in them byte for byte, but for a sentence that names a session's fork as the writer of a ledger entry or a marker. Correct the opening.
- [ ] `dispatch_discipline_instructions.md`: remove the write-point bullet on the fixes of a user-review round typed in a terminal, and whatever `## Commit mechanics` says for that session alone, such as a call that pushes, if no remaining flow of the module's citers makes it.
- [ ] `task_plan_writing_instructions_autonomous.md` → the clarification channel: the flow host writes every question file of a typed round but the screen's, the fixes of its interactive tests included. Remove the sentences on a session that asks live and writes no file. In the list of who reads a pair, the user-review-fix flow's pairs include those of these fixes. `## Ask-vs-assume policy` keeps its heading and its rules, which `plugin/agents/layer-implementer.md` cites.

**Verification:**

- For each heading this task removes, `git grep -n` for its text and its section number over `plugin`, `cli` and `docs` finds no citation of this module's section outside:
  - the files Tasks 21 to 25 change;
  - the fixes fork, `plugin/instructions/user_review_fixes_instructions_autonomous.md`, which Task 22 deletes;
  - the comment in `cli/test/flow-walker-ui-and-reentry.test.mjs` that names §2.5 as the source of a literal;
  - the dated records under `docs/`, which keep their text: `docs/sandbox-verification.md` cites §2.2 and §2.5.

  The same section numbers of another document, such as `docs/guard-verification.md` §2.2, are not citations of this module.
- `git grep -nE "findings:|asks? (the user )?live" -- plugin/instructions/autonomous_pause_and_ledger.md plugin/instructions/dispatch_discipline_instructions.md plugin/instructions/task_plan_writing_instructions_autonomous.md` prints no line about an autonomous flow's session.
- `git diff` shows no change under `### 1.6`, but for a sentence that names a session's fork as a writer, and none in the fenced templates of `### 1.3`.

**Deviations from plan:**

- **Assumption:** `## 3. Interaction with the clean-tree invariant + hard boundary` became `## 3. Hard boundary`, because only the protected-branch bullet is left under it. No file under `plugin`, `cli`, `docs`, `devscene-flow-host` or `.claude` cites the old heading, so it is reversible.
- **Assumption:** the file table of `### 2.1` also says that on a headless run the watcher removes `PAUSE` and `PAUSE_ACK` at the resume (`cli/templates/scripts/autonomous-watcher.sh`), beside the user's deletion of `PAUSE`, which holds for a run typed in a terminal. Reversible: one table cell each.
- `dispatch_discipline_instructions.md`: the pushed call was the fixes session's alone, since no remaining flow that cites the module pushes. `## Push` and the sentence of `## Best-effort — never a gate` on a failed push changed with it.

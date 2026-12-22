### Task 14 — Bring the ledger contract, the engine command and the flow document in line

**Goal:** Make the files around the fixes fork agree with it: a round's `R5` rides on the commit of its summary section, and the flow document says a round has one.

**Depends on:** Task 13, which adds `## Override M — the round's section of the run summary (autonomous fork only)` to `plugin/instructions/user_review_fixes_instructions_autonomous.md`. After the completion check passes, the session writes the section, then commits it with `--artifact run-summary --flip R5 --push`; when the write or the commit fails, `R5` is flipped alone.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] `autonomous_pause_and_ledger.md` §1.8. **When.**: the check comes before the terminal entry's flip, with only the round's summary section written between the two. **Pass.**: flip the terminal entry as the driving fork's override states, alone or on the summary's commit, and go on to the Done summary. Leave the task engine's order as it is, and change §1.6 only where it says which closing steps ride on a commit.
- [ ] `plan_orchestration_instructions_autonomous.md` → `## Autonomous-fork commit points — the clean-tree invariant (single source of truth)`, the user-review-fix list: add the round's summary section with `R5`, the round's last commit, citing Override M. Nothing else in that file changes.
- [ ] `branch-start-user-review-fix-autonomous.md`. Step 5: do not halt on the branch's run summary file, `<state_dir>/run_summaries/<branch>.md`, while the ledger has `R5c` resolved and `R5` `[ ]`; a session stopped before its commit left it, and Override M commits it. Step 7: name Override M in the list of the fork's overrides.
- [ ] `AUTONOMOUS_FLOW.md`: the **Run summary file** row cites both forks' overrides and says that only the task run records agents' reports. **6. The closing phase (Phase D).** says that each autonomous round adds its own section, written by the engine session through the same script and committed with `R5`.

**Verification:**

- `grep -rn "R5" plugin/instructions plugin/commands plugin/docs` shows no sentence that still says `R5` is always flipped alone or before the summary.
- `git diff` on `plan_orchestration_instructions_autonomous.md` adds one list item and removes nothing.
- Every cited heading exists, byte for byte.

**Deviations from plan:**

- **Assumption:** Step 5's exception reads the *active round's* ledger, where the plan says *the ledger*: an older round's ledger is re-seeded, so its leftover file is not that round's Override M to commit. Reversible: one phrase in `branch-start-user-review-fix-autonomous.md`.

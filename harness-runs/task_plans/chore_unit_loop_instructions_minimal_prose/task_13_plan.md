### Task 13 — Bring ledger creation, flips, resume and the completion check to the bar

**Goal:** State how a fork creates, flips, resumes from and closes the ledger, without the reasons and the descriptions of other components.

**Depends on:** Task 2 (the notes are in `docs/instruction-files.md` → `## 4. The ledger and the pause protocol`) and Task 12, which trimmed the sections above and left the marks, the switch list and the templates in `### 1.3`.

**Where this task stops.** It edits `### 1.4 Creation` to the end of `### 1.8 Completion check — no Done summary over an unresolved ledger`. Task 14 owns `## 2.` and `## 3.` Task 16 updates the test comment that quotes the old **Idempotency** wording.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. Keep every instruction, fact and edge case it acts on.

**Fixed text.** Every heading, and the numbers of §1.7's steps. In §1.6: `Call each wrapper once, alone.` with the **Once, alone** definition, for the agent named below, and the label **Idempotency:**, which `plugin/instructions/task_plan_writing_instructions_autonomous.md` cites as `§1.6 → **Idempotency**`. The words after that label may be reworded. Every command and subject.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] **`### 1.4 Creation`.** Task engine: create once, never reset an existing ledger, write the `## Run mode` block and the seeded `[-]` entries in one write. User-review engine: compare the header's round with the active round, and resume, re-seed or create; keep the warning that a skipped comparison voids the round. Mid-branch flag change: the live file, the recorded `phases:` line and the markers change together or not at all. The screen entry: keep its rules for both engines, for a later launch, for a ledger with no `P0` / `R0` line and for a parked screen. Keep, in two sentences, what a session finds when the run driver made the ledger: it already exists, and `P0` may still be `[ ]`, in which case a passed screen flips it. Cut the rest of the driver's account, which `docs/flow-graph-walker.md` holds.
- [ ] **`### 1.5 Who flips`.** Keep which fork flips which entries, that the run driver flips `Ds`, `Do` and `Dc` when it ran them, that sub-agents never touch the ledger, that `P0` and `R0` never return to `[ ]`, that no fork flips a `[-]` entry, and that `[x]` is never written over a phase that never ran, with its remedy: correct the seeding. Cut the arguments.
- [ ] **`### 1.6 How to flip / create …`.** Keep the two forms and when each applies, the creation call, the literal-spelling rule, `<MAIN_REPO>`'s copy, the exit list, the idempotency of a re-run under its label (a flip or ride-on call issued again exits 3, commits nothing and still pushes), the three `--flip` refusals that no re-run lifts, the `ledger_flipped:` and `pushed:` values with what to do about each, and the never-repair rule as a pointer to `unit_loop_core.md` step 5. Cut why the sandbox needs it, how the wrapper commits, and the sentence on dispatch cost where `## 3.` repeats it.
- [ ] **`### 1.7 Resume-from-ledger …`.** Keep steps 1 to 5 as instructions, with: skip `[x]` and `[-]`; a review index on disk whose `*g` is `[ ]` is regenerated unless an answered question is pending for it; for `P1` and `P2` the saved walk gives the position, the ledger wins a disagreement, and a draft on disk with no usable walk is reviewed again; `PAUSE_PROGRESS.md` is a hint. Keep the Run gates paragraph and its older-ledger case. Cut the paragraph opening `This is what makes resume deterministic` and the whole of **Consumer cost of the third marker**.
- [ ] **`### 1.8 Completion check …`.** Keep when it runs, what it reads, the predicate, the pass and fail arms, that the halt is unconditional and names every unresolved entry id and phase, the four remedies the hand-off lists for the operator, and that the fork never edits a marker to pass its own check. Cut **Cost, and interaction with the invariants** and the reasoning about the ask-vs-assume policy, keeping the rule that it does not apply.

**Kept, and who needs it:**

| Kept text | Agent that goes wrong without it |
|---|---|
| The round comparison and its warning | A round-2 fork that reads the first round's finished ledger and skips the whole cycle. |
| `Call each wrapper once, alone.` and the **Once, alone** definition, with every form it bans | An unattended fork that adds `&& echo` or a pipe to the ledger call and has it refused, so the flip never lands. |
| **Idempotency:** and its rule | A resumed fork that reads exit 3 on a repeated flip as a failure and halts. |
| The literal-spelling rule | An unattended fork whose call carries `$REPO_ROOT` and is refused. |
| Exit 4: the same call may be issued again | A fork that parks over a branch that only moved. |
| The three `--flip` refusals | A fork that retries a call that can never succeed. |
| A regenerated index when `*g` is `[ ]` | A resumed orchestrator that fixes findings from a half-written review. |
| The operator chooses the remedy | A fork that corrects the ledger to reach its Done summary. |

**Verification:**

- `git diff HEAD -- plugin/instructions/autonomous_pause_and_ledger.md` touches no heading, nothing above `### 1.4 Creation` and nothing from `## 2.` on.
- Every command, subject and quoted output line of §1.6 is byte-identical.
- `git grep -n -E -e 'canonical-doc|§1\.[4-8]|### 1\.[4-8]' -- plugin` — each citing sentence still finds what it cites.
- Each removed driver fact is in `docs/flow-graph-walker.md`, and each removed note is in `docs/instruction-files.md`, section 4. Name in the return any that is in neither, and keep it in the file.

**Deviations from plan:**

- The Work bullet for `### 1.7` cuts the paragraph opening `This is what makes resume deterministic`, and the last Verification bullet keeps any removed note that is in neither document. That paragraph's argument is in neither. It was cut, as the Work bullet names it outright and it instructs nothing beyond steps 1 to 5.
- `### 1.6` keeps one clause of the sandbox reason, that the run copy's own wrapper runs inside the sandbox and cannot move the branch, because `plan_orchestration_instructions_autonomous.md`, `user_review_fixes_instructions_autonomous.md` and `plugin/docs/AUTONOMOUS_FLOW.md` cite §1.6 for it.
- Two facts in neither document stay in the file: each phase's gate re-reads the live configuration (`### 1.4`, **Tie-break**), and a later file that parks stops the run at the screen, so `P0` / `R0` never revert (`### 1.5`).

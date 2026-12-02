### Task 5 — State the one-commit flip rule and the new exits in the ledger module and unit loop

**Goal:** Make the plugin's canonical ledger statement describe the decided rule: the commit that makes a phase's last artifact durable carries that phase's flip through `--flip <id>`, and a phase with no closing artifact flips alone. Make every place that reads the commit wrapper's exit map read exits 4 and 5 and the new `pushed:` values, so a session never meets an exit its instructions do not name.

**Depends on:** Task 1. That task defines the contract this prose cites:
- `--flip <id>` on every front-end form but `ledger` / `ledger-flip`;
- the refusals on `[-]`, on a missing entry, and on `--unit task` / `review_item` while the index keeps another `[ ]`;
- `ledger_flipped:`;
- front-end exit 4 (ref lock, no commit made) and exit 5 (`--require-work`, no work file);
- `pushed:` `yes|no|failed|gone|refused`.

This task restates none of the wrapper's internals. It names the call forms and what a reader does with each result. The planning fork's own overrides are **Task 6's**, and the orchestration fork's are **Task 7's**.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md` (§1.2, §1.6)
- `plugin/instructions/unit_loop_core.md` (`## The unit loop` step 5)
- `plugin/instructions/dispatch_discipline_instructions.md` (`## Commit mechanics`, the exit sentence)

**Work:**

- [ ] §1.2: replace "every flip that carries an artifact therefore lands *after* the commit that made it durable" with the one-commit rule. A flip that carries an artifact lands **in** the commit that makes the phase's last artifact durable, so a crash or pause can never leave the work committed with the entry still `[ ]`. A phase whose closing step writes nothing flips alone. Keep the recorded-outcome condition word for word.
- [ ] §1.6: give the two flip forms, each spelled literally in the section's existing style:
  - the ride-on form, `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact <kind> … --flip <entry-id> --push`, or a `--unit` call with `--flip <entry-id>`;
  - the flip-alone form, which keeps its edit-then-`--artifact ledger-flip --entry <entry-id> --push` call.

  Then add the wrapper's results:
  - `--flip` refuses a `[-]` entry, a missing entry, and a `task` / `review_item` unit whose index keeps another `[ ]`;
  - `ledger_flipped:` names the line;
  - re-running an already-landed ride-on call is exit 3, with the push still running;
  - exit 4 means nothing was committed and the same call may be issued again.

  Keep **A landed commit is never repaired.** unchanged.
- [ ] §1.6's push sentence: name the five `pushed:` values. `refused` is the push guard's refusal of the commits to send: its record fails the run through the watcher, and the flow does nothing about it. `gone` means the remote deleted the branch, which no later push re-creates. `failed` is transient and non-blocking. None of them undoes the commit.
- [ ] `unit_loop_core.md` step 5: "**1 or 2** — the `error:` line it prints `<escalate>`s" becomes "**1, 2 or 4**", with one clause saying that 4 means the branch moved or its ref could not be locked and nothing was committed. Change nothing else in step 5: the unit loop passes neither `--flip` nor `--require-work` here, and its ride-on form comes with Phase A's commit nodes. In `dispatch_discipline_instructions.md` → `## Commit mechanics`, add exit 4 to the exit list in the same words, keeping the best-effort, logged-never-a-gate rule.
- [ ] Re-derive the readers of every phrase you change, with `grep -rn` over `plugin/` for "lands *after* the commit", "**1 or 2**" and "`pushed: failed`". Make sure no other file quotes the old wording as a cited anchor; one that does is either Task 6's or Task 7's target, or this task's.

**Verification:**

- `grep -n -- '--flip' plugin/instructions/autonomous_pause_and_ledger.md` shows both forms in §1.6. `grep -n 'lands \*after\* the commit' plugin/instructions/autonomous_pause_and_ledger.md` finds nothing.
- `grep -n '\*\*1, 2 or 4\*\*' plugin/instructions/unit_loop_core.md` finds step 5.
- Every `## …` heading these files carried before the edit is still present byte-identical. A cited heading is a wire (`.claude/context/plugin.md` → `## Citation`).

**Deviations from plan:**
- `dispatch_discipline_instructions.md` → `## Commit mechanics`: the dirty-tree revert delta reads "An exit 1, 2 or 4" rather than "An exit 1 or exit 2". Exit 4 also leaves the just-written record uncommitted, and `## Best-effort — never a gate` sends the reader to this delta for what to revert. Without the change, a session that met exit 4 would not know to revert the record.
- §1.6 has three further edits the plan did not list. All three are needed to keep the section consistent with the two flip forms. (1) The exit list also names 5 (`--require-work`). (2) The subject sentence says that a ride-on flip lands under its carrying commit's subject, while a flip-alone flip lands as `chore: Flow progress …`. (3) The `--flip` refusal paragraph says the refusal is one "no re-run lifts", so it does not conflict with the existing "re-run it as a plain single-statement command" sentence, which is kept.
- Reader sweep: the old phrasings ("lands *after* the commit", "**1 or 2**") still appear only in `docs/run-phases-graph-research/03-commit-push-tick.md` and `docs/run-phases-graph-research/reviews/03-commit-push-tick.md`. Those are point-in-time research quotes, not cited anchors, so they were left unchanged. The `pushed: failed` readers (`improvement_observations_instructions.md`, `plan_orchestration_instructions_autonomous.md`, `user_review_fixes_instructions_autonomous.md`) belong to Task 7 according to the story index's change table.

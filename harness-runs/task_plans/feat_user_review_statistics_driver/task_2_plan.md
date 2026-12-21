### Task 2 — Count a round's five closing entries in `hr_ledger_phases`

**Goal:** Make the shell reader of the flow-progress ledger treat a user-review round's last phase as done only when all five of its closing entries are resolved. Then neither the watcher nor a GitHub run's progress comment reports a round as finished early.

**The ids this task reads.** They are the round's closing entries, which Task 4 also writes into the round's ledger template; this task needs nothing from that template. In run order, after `RG`: `R5d` (docs phase), `R5s` (post-user-review statistics), `R5o` (improvement observations), `R5c` (clarification digest), then `R5` (completion check and Done summary), which stays last. `phases.docs` `false` seeds `R5d` `[-]`. The task engine's `Dd`, `Ds`, `Do`, `Dc` and `D` are unchanged.

**Where this task stops.** It does not change when the watcher launches the run driver: a round is ready whatever its ledger holds. It does not change the prompt the watcher gives the engine session after a hand-off, either. The engine session reads where to start from the ledger. The self-adopted copies under `scripts/` are re-rendered after the merge and are never edited here.

### Targets

- `cli/templates/scripts/lib/harness-run-lib.sh`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/test/ledger-phases.test.mjs`
- `cli/test/remote-progress.test.mjs`
- `cli/test/watcher-ledger-classification.test.mjs`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] **`hr_ledger_phases`.** In the user-review arm, `p4` becomes `R5d R5s R5o R5c R5`. The header comment says that phase 4 groups each engine's closing entries. An id absent from the file stays unsettled, with no fallback for a ledger written before this change, because the task prompt rules out a migration. The task arm is unchanged.
- [ ] **The adopter's ledger README.**
  - The first paragraph's list of a hands-on-review round's entries ends with *"Run gates and closing steps"* in place of *"Run gates and statistics"*.
  - The paragraph opening *"The writer is always the run's **driving fork**"*: the run driver also flips a round's statistics entry, `R5s`, when it updates the round's branch statistics. The best-effort sentence covers a round's four closing steps before its last entry too: `R5d`, `R5s`, `R5o`, `R5c`.
  - The paragraph opening *"The file is created once per branch"*: after a pass, the engine session continues at the round's docs entry while it is open, and at its improvement-observations entry after the driver's statistics.
- [ ] **The id lists.** `REVIEW_IDS` in `ledger-phases.test.mjs`, `remote-progress.test.mjs` and `watcher-ledger-classification.test.mjs` gains `R5d`, `R5s`, `R5o` and `R5c` before `R5`, so every "finished" round fixture is finished under the new rule. The same goes for the two inline round-id lists in `watcher-planning-driver.test.mjs`. A fixture there whose open list names `R5` because the round's closing steps have not run also opens the four new ids.
- [ ] **New cases in `ledger-phases.test.mjs`**, with the file's header rule extended to name them:
  - with every other id settled, leaving each of the five closing ids open in turn keeps phase 4 `pending`, and `hr_run_ledger_state` answers `unfinished` for the active round;
  - `R5d` at `[-]` with the other four `[x]` is `done`, and the round is `finished`;
  - a round ledger with `R5` `[x]` and no `R5s` line is `pending`.
- [ ] **New case in `remote-progress.test.mjs`:** for a round with everything through `RG` and `R5d`, `R5s`, `R5o`, `R5c` done and `R5` open, the comment's line for the round's last phase reads as in progress, in the label the suite's existing round cases use. With `R5` done too, it reads as done.

**Verification:**

- Each of the four edited suites passes when run on its own: `ledger-phases`, `remote-progress`, `watcher-ledger-classification` and `watcher-planning-driver`.
- `git grep -n "'RG', 'R5'\]" -- cli/test` reaches no id constant.
- The task-engine cases in `ledger-phases.test.mjs` pass with their expectations unedited.

**Deviations from plan:**

- **Evidence note — the header's run-red claim for the new `ledger-phases.test.mjs` cases.** The mutations were run through a scratch probe (`bash scripts/scratch-run.sh harness-runs/scratch/r5_mutations.mjs <repo_root>`) that sources a mutated copy of `cli/templates/scripts/lib/harness-run-lib.sh` and calls `hr_ledger_phases` on the same ledger shapes the new cases write, not by rerunning the suite against a mutated `init` output. Result: each of `R5d`, `R5s`, `R5o`, `R5c`, `R5` dropped from `p4` turns that id's left-open ledger from `user_review 1 done done done pending` to `… done done done done`; `R5s` dropped turns the no-`R5s`-line ledger the same way; `[-]` no longer settling turns the skipped-`R5d` ledger from `… done` to `… pending`. The tracked template was never mutated.
- **Assumption:** `watcher-planning-driver.test.mjs` → `ROUND_GATES_PASSED_HANDOFF` keeps its driver stdout `next: R5`; only its ledger's open list gained the four new ids, since the driver's hand-off line is outside this task's targets and the watcher does not key on it here. Reversible by editing that one literal.

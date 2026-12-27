### Task 11 — Bring the shipped texts in line

**Goal:** The files an adopter receives say that a user-review round typed in a terminal is driven up to its updated UI-test plan.

**Depends on:** Task 4. `run` and `returned` with `--engine user_review` take a round's start, its fix planning, its fixes and its UI-test plan update, and end in `action: done` with `next:` naming the first open entry after `RU`: `R4`, or `RG` when `R4` is `[-]`. `observations` adds what the flow host noticed during the planning, the fixes and the update.

**Where this task stops.** It changes comments and prose. No script changes what it does, and no graph file is edited: that would change the digest every running round has recorded. This repository's own copies are Task 17's.

### Targets

- `cli/templates/scripts/flow-walker.sh`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/improvement_observations/README.md`
- `cli/templates/state-dir/ui_test_plans/README.md`

**Work:**

- [ ] `flow-walker.sh`, the header: **USAGE** on how far a round is driven and where it is handed over, what `observations` writes, and the `done` action's `next:` for `user_review`.
- [ ] `scripts/README.md`: the sentence on the verbs `run` and `returned`: a round is driven up to its updated UI-test plan, and the steps and flips after it are the session's.
- [ ] `flow_progress/README.md`: in a round typed in a terminal the flow host writes `R0` and flips `R1`, `R2`, `R3` and `RU`, and the session flips every entry after them. Both paragraphs that say this.
- [ ] `improvement_observations/README.md`: the flow host's sections of such a round cover the planning, the fixes and the UI-test plan update, and the session's block holds what it saw from the entry after `RU` on.
- [ ] `ui_test_plans/README.md`: in a round started from a terminal the flow host commits the update, together with the ledger's tick, as the run driver does on a headless round. A semi-autonomous round is described as before.

**Verification:**

- `git grep -nE "implemented fixes|after .?R3|planning and (its|the) fixes" -- cli/templates` has no hit that still gives a session the UI-test plan update of a round typed in a terminal.
- The line `devscene-flow-walker` prints for each action and the header's **OUTPUT** agree.

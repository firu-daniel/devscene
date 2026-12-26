### Task 14 — Bring the shipped texts in line

**Goal:** The files an adopter receives say that a user-review round typed in a terminal is driven up to its implemented fixes.

**Depends on:** Task 6. `run` and `returned` with `--engine user_review` take a round's start, its fix planning and its fixes, and end in `action: done` with `next:` naming the first open entry after `R3`: `RU`, or `RG` with `phases.qa` off. `observations` adds what the flow host noticed during the planning and the fixes.

**Where this task stops.** It changes comments and prose. No script changes what it does, and no graph file is edited: that would change the digest every running round has recorded. This repository's own copies are Task 20's.

### Targets

- `cli/templates/scripts/flow-walker.sh`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/improvement_observations/README.md`

**Work:**

- [ ] `flow-walker.sh`, the header: **USAGE** on how far a round is driven and where it is handed over, what `observations` writes, and the `done` action's `next:` for `user_review`.
- [ ] `scripts/README.md`: the sentence on the verbs `run` and `returned`: a round is driven up to its implemented fixes, and the steps and flips after them are the session's.
- [ ] `flow_progress/README.md`: in a round typed in a terminal the flow host writes `R0` and flips `R1`, `R2` and `R3`, and the session flips every entry after it. Both paragraphs that say this.
- [ ] `improvement_observations/README.md`: the flow host's sections of such a round cover the planning and the fixes, and the session's block holds what it saw from the entry after `R3` on.

**Verification:**

- `git grep -nE "R3.? (after|on)|up to its committed fix plan|during the (round's )?planning" -- cli/templates` has no hit that still gives a session the fixes of a round typed in a terminal.
- The line `devscene-flow-walker` prints for each action and the header's **OUTPUT** agree.

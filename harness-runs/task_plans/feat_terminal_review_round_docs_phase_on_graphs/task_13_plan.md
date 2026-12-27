### Task 13 — Bring the shipped texts in line

**Goal:** What `init` ships says who runs the documentation phase of a user-review round typed in a terminal.

**Depends on:** Task 5. The facts to state:

- `run` and `returned` with `--engine user_review` drive a round's start, fix planning, fixes, UI-test plan update, gates and documentation phase, up to the ledger entry `R5d`.
- They hand the round to the session twice: at `R4`, when it is open, for the interactive tests, after which the session ticks `R4` and issues `run` again; and at the first open entry after `R5d`, from which the rest of the round is the session's.
- In the documentation phase the flow host surveys, keeps the target list and the registers, has each document written and reviewed, commits, pushes and ticks `R5d`. The session starts the agents and puts the questions to the user.
- A phase found off is asked about in the terminal and has the same two outcomes as in a headless round.
- Before the run puts back or commits a change of the user's in the target list, a target's document, the `INDEX`, `needs_review.md` or a target's review folder, it asks. At the end of the phase it puts back only what is its own.
- `observations` writes what the flow host noticed during the planning, the fixes, the UI-test plan update, the gates and the documentation phase.

### Targets

- `cli/templates/scripts/flow-walker.sh` (header), `cli/templates/scripts/README.md`
- `cli/templates/state-dir/docs_catalog/README.md`, `cli/templates/state-dir/flow_progress/README.md`, `cli/templates/state-dir/improvement_observations/README.md`

**Work:**

- [ ] `flow-walker.sh`: the passages on `run`, `returned` and `observations`, and in **OUTPUT** what `next:` can name for `user_review`: `R4` while it is open, else, with `R5d` ticked or `[-]`, the first open entry after it. No line of code changes.
- [ ] `README.md` of the scripts, where it says how far a typed round is driven.
- [ ] `docs_catalog/README.md`: the sentences that give a round's session the phase, in the opening paragraph, in the paragraph on the target list and in the one on who writes here. The section on a delivery run typed in a terminal covers a hands-on-review round too, with `R5d` for `Dd`, and its heading says so. Update every pointer to that heading.
- [ ] `flow_progress/README.md`: who flips `R5d` in a typed round, what the session flips after it, and who asks when the phase is found off.
- [ ] `improvement_observations/README.md`: the documentation phase joins the parts the flow host keeps notes of, and the session's block starts at the entry after `R5d`.

**Verification:**

- `git grep -nE "R5d|after .?RG|the session (itself|does|runs)" --` over the edited files: every hit agrees with the facts above.
- The diff of the shell script touches comment lines alone.
- Each pointer to a changed heading in these files resolves.

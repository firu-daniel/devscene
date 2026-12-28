### Task 14 — Bring the shipped script and texts in line

**Goal:** What `init` ships offers no call to fetch the observations, and says who runs the statistics and the observations of a user-review round typed in a terminal.

**Depends on:** Task 9: `devscene-flow-walker` has no `observations` verb. The facts to state:

- `run` and `returned` with `--engine user_review` drive a round from its start through its improvement observations, up to the ledger entry `R5o`.
- They hand the round to the session twice: at `R4`, when it is open, for the interactive tests, after which the session ticks `R4` and issues `run` again; and at the first open entry after `R5o`, from which the rest is the session's: the clarification digest `R5c`, the completion check and the run summary `R5`.
- The session starts the statistics writer and puts the questions to the user. The flow host commits the statistics with `R5s` and the observations with `R5o`.
- The session notes what went wrong in the interactive tests in `<state_dir>/scratch/session_observations/<branch>/user_review_<n>.md`. The flow host adds the notes to the observations and removes the file.
- Until that step the flow host keeps what it notices outside the branch's file. The step writes one section per typed start that noticed something, then the derived entries under `# User-review fix round <n>`. The session writes no block of its own.

### Targets

- `cli/templates/scripts/flow-walker.sh`, `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`, `cli/templates/state-dir/improvement_observations/README.md`, `cli/templates/state-dir/scratch/README.md`
- `cli/test/flow-walker-hand-off.test.mjs`

**Work:**

- [ ] `flow-walker.sh`: `observations` leaves the two `case` lists, with the condition that spared it `--flows`, and every passage of the header: **USAGE**, **OUTPUT**, **EXIT CODES** and **HAND-OFF**. The passages on `run` and `returned` and what `next:` can name for `user_review` follow the facts above.
- [ ] `flow-walker-hand-off.test.mjs`: remove the verb's cases and its mention in the header. Keep what one of them alone proved, on `run` or `returned`.
- [ ] `README.md` of the scripts, where it says how far a typed round is driven.
- [ ] `flow_progress/README.md` and `improvement_observations/README.md`: who flips `R5s` and `R5o`, who writes which part of the file and when, what an absent file means after a typed round, and that the flow host takes this machine's paths out of the text, with no pointer to a section on commits in the plugin's module. A round typed in a terminal no longer counts as a run without the driver.
- [ ] `scratch/README.md`: the named exception covers a round's notes file too.

**Verification:**

- `git grep -nE "flow-walker\.sh observations|\bobservations\)|R5d|R5s" -- cli/templates/scripts/flow-walker.sh cli/templates/scripts/README.md cli/templates/state-dir`: no hit offers the call, and every other hit agrees with the facts above.
- The hand-off suite passes. A `flow-walker.sh observations …` in a provisioned checkout gets the command's own refusal of an unknown subcommand; `test_flow_walker.py` holds that text, so add no case here.
- `bash -n` accepts the script. The header's **REPRO** block still holds.

**Deviations from plan:**

- `bash -n cli/templates/scripts/flow-walker.sh` was refused by the permission mode, so it was not run on its own. That the script parses rests on `bash scripts/typecheck.sh`, whose `check-shell-parse` step parses every shell script git lists: 134 files, 0 failed.
- The **REPRO** block was not executed. That it holds rests on reading: no command or output it names changed, and the hand-off suite covers its unprovisioned, `check-round-file` and flat-state steps.

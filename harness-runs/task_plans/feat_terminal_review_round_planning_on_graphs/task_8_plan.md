### Task 8 — Hand the observations of a round's planning over once

**Goal:** What the flow host noticed while a typed round was planned is kept until the round's own observations step, can then be put into the branch's file by one call, and is never recorded a second time.

**What is there.** In a typed run `Observations` keeps its entries in a record outside the checkout, which a headless run of the branch reads as its own. The flow host's own observations step writes them out in a task run. In a user-review round that step is the session's, at entry `R5o`, long after the flow host handed over.

**Where this task stops.** It adds the method and the end of a call. Task 9 binds the observations for this engine. Task 10 gives the session the command. Task 23 has the session call it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/observations.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_observations.py`
- `devscene-flow-host/tests/test_observations.py`
- `devscene-flow-host/tests/test_terminal_observations.py`

**Work:**

- [ ] `Observations.hand_over() -> int`, for a target with `users_checkout`: it goes on with the recorded drive and writes every entry not yet committed into the branch's file, in place and under its drive's heading, as `release` does. It commits nothing and returns how many entries it added. With none it writes nothing: no bare heading, and no new file. A second call adds nothing.
- [ ] `hand_over` keeps an uncommitted `# User-review fix round <n>` block that is in the file: an interrupted session may have written it. A headless `start` still drops such a block, as today.
- [ ] After it has written, the record is marked `handed_over`. `start` and `resume` that find the mark read `HEAD`'s ledger. With `R5o` resolved there the session's step is over, so the recorded entries are dropped and a next round never writes them again, also when the user has since removed them from the file. With `R5o` open they are recovered as today, and an entry the file already holds under its heading is not added twice. A record without the mark is read as today.
- [ ] A write that fails raises for the caller and leaves the record unmarked.
- [ ] `end_call` takes the engine. On `user_review` the run's step has landed when `HEAD`'s ledger is the active round's and its `R5o` is resolved. Then `finish` commits what is left, and else `suspend` keeps it. Update both docstrings.

**Verification:**

- `test_observations.py`: entries of two calls handed over once and in order; a file that already holds other sections and the user's own text; an uncommitted round block kept; the count; nothing to hand over; a failed write; the next `start` with `R5o` resolved and with `R5o` open, and once more after the entry was deleted from the file.
- A headless `start` after a hand-off with no `hand_over` recovers the entries, as after a killed drive.
- `test_terminal_observations.py`: `R5o` open, resolved, and resolved in an older round's ledger, which keeps the observations.
- The cases already in both files pass unchanged.

**Deviations from plan:**

- **Assumption:** `end_call`'s `engine` defaults to `task`, because the existing cases and `commands/terminal_run.py`, which Task 9 edits, call it without one. Reversible: Task 9 passes it.
- **Assumption:** the `handed_over` mark survives a later `start` or `resume` that finds `R5o` open and records nothing new, and goes as soon as an entry changes or a commit lands, so an entry not yet handed over is never dropped. Reversible: one flag in `Observations`.
- **Assumption:** `hand_over` on an unbound object or a target without `users_checkout` is a `ValueError`, since the plan defines it for `users_checkout` only. Reversible: one guard.

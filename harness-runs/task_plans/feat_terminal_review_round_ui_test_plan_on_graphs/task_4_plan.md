### Task 4 — Show in the command what a typed round does up to its update

**Goal:** `run` and `returned` with `--engine user_review` print the writer of the UI-test plan update, ask what a headless round parks on, and end in the first open entry after `RU`; the commands' own descriptions say so.

**Depends on:** Task 3: `run_engine` goes on from the last fix into the update and hands off after `RU`.

**What should need no code.** `commands/terminal_run.py` already gives the engine its whole table, prints a node's heartbeat, archives the pairs a call used and commits the reports. Change code there only where a case below shows it is needed.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py`
- `devscene-flow-host/tests/test_terminal_review_round.py`

**Work:**

- [ ] The docstrings of both modules: a user-review round is driven up to its updated UI-test plan and handed over at the first open entry after `RU`; `observations` hands over what the planning, the fixes and the update noticed.
- [ ] `test_terminal_review_round.py`, new cases with `phases.qa` on: the printed block of the writer, its heartbeat `[QA · ui-test-augment · iter 0] → ui-tests-plan-writer` and its whole prompt; `action: done` with `next: R4`; the writer's questions as `action: ask`, whose `then:` goes on in the same round; STOP, PAUSE, the kill switch and three overloads, each with its `go_on:` sentence.
- [ ] The writer's answered pair is archived once the update is committed, and not before.

**Verification:**

- Every printed line is compared with a literal.
- A round with `R3` ticked, typed again, prints the writer in one call, with nothing asked in between.
- `returned` with the token of an earlier step is refused with exit `1` and changes nothing.
- The cases with the phase off pass unchanged.

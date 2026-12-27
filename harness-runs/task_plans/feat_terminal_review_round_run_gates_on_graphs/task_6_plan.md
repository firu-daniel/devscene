### Task 6 — Show in the command what a typed round does up to its gates

**Goal:** `devscene-flow-walker run` and `returned` with `--engine user_review` print the right action at each step of a round's gates, and the command's own text says how far they go.

**Depends on:** Task 5: a typed `user_review` drive ends handed over at `R4` while it is open, then, with `R4` resolved, runs the gates and ends at the first open entry after `RG`. `WaitNeeded` leaves it while a gate round runs.

**What is there.** `commands/terminal_run.py` already prints `action: wait` for any engine, archives exactly the pairs `TerminalDrive.consumed()` names, and commits the run reports. No new action or line is needed.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py`
- `devscene-flow-host/tests/test_terminal_review_round.py`

**Work:**

- [ ] Docstrings of both modules: `run` and `returned` drive a round's start, fix planning, fixes, UI-test plan update and gates; they hand over at `R4` when it is open, for the interactive tests, after which the session ticks it and types the command again; and then at the first open entry after `RG`. `observations` hands over what the flow host noticed in all of these.
- [ ] Change code only where a case below shows that the command still assumes the round ends at `RU`.
- [ ] `test_terminal_review_round.py`: the cases that ended in `next: RG` go on to a planted gate round. Plant the run copy's `run-test-suite.sh` through `fake_launcher.py` as `test_terminal_task_run.py` does.
- [ ] New cases: the whole output of a call that starts a round and waits, of the one that collects a pass, and of the one that hands out the plan's writer; the hand-over at `R4`, then a second `run` that starts the gates; the question after a fifth failed round; and STOP, PAUSE and the kill switch between two calls of a running round.

**Verification:**

- Each printed action is compared whole, with its `note:` lines, `waiting_for:`, `then:` and `next:` as literals written from the module's grammar.
- A `returned` with an old step's token exits `1` and changes nothing.
- A question about the gates is archived once its answer was used and not before.

**Deviations from plan:**

- The gate script is planted with `fake_launcher.py` → `plant_rounds`, not with `plant_suite` as `test_terminal_task_run.py` does. `plant_suite` writes to `scripts/` in the gated tree, and this suite's `scriptsDir` is `bin`; `plant_rounds` takes the directory and keeps its record outside the checkout.
- No case showed the command still assuming that a round ends at `RU`, so only the two modules' docstrings changed.

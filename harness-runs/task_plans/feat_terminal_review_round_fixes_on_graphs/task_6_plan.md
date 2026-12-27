### Task 6 — Show in the command what a typed round does up to its fixes

**Goal:** `run` and `returned` with `--engine user_review` print each implementer and reviewer of a fix, ask what a headless round parks on, and end in the first open entry after `R3`; the commands' own descriptions say so.

**Depends on:** Task 5: `run_engine` goes on from the committed plan into the fixes and hands off after `R3`.

**What should need no code.** `commands/terminal_run.py` already gives the engine its whole table, prints a row's own heartbeat, archives the pairs a call used and commits the reports. Change code there only where a case below shows it is needed.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py`
- `devscene-flow-host/tests/test_terminal_review_round.py`

**Work:**

- [ ] The docstrings of both modules: a user-review round is driven up to its implemented fixes and handed over at the first open entry after `R3`; `observations` hands over what the planning and the fixes noticed.
- [ ] `test_terminal_review_round.py`: the cases that end in `next: R3` go on to a fix or end in the entry after it. New cases over a plan with two findings: the printed block of an implementer and of a reviewer, with the heartbeats `[A · Item 1 · <layer> · iter 0] → layer-implementer` and `[A · Item 1 · <layer> · iter 0] → layer-reviewer`; a blocker as `action: ask`, whose `then:` goes on in the same round; STOP, PAUSE, the kill switch and three overloads, each with its `go_on:` sentence.
- [ ] The case in which an answered question of the fixes stays for the session is replaced: the flow host now takes it, the fix it names gets it, and the pair is archived once that fix is committed.

**Verification:**

- Every printed line is compared with a literal.
- A planned round typed again prints its first implementer in one call, with nothing asked in between.
- `returned` with the token of an earlier step is refused with exit `1` and changes nothing.

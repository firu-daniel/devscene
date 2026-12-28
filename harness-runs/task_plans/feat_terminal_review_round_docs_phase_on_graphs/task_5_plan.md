### Task 5 — Show in the command what a typed round does up to its documents

**Goal:** `devscene-flow-walker run` and `returned` with `--engine user_review` print the documentation phase's actions, and the command's docstrings say where a round is handed over.

**Depends on:** Task 4: a typed round goes from its passed gates to the docs row in one call and hands over at the first open entry after `R5d`.

**What is there.** `commands/terminal_run.py` gives the engine's whole table and prints whatever the drive ends in. A docs row sets each agent's heartbeat itself (`PendingAgent.heartbeat`), as in a task run. So no line of code is expected to change. When a case fails for a reason in the source, fix it in `commands/terminal_run.py` and report it as a deviation.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`, docstrings
- `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py`, docstring
- `devscene-flow-host/tests/test_terminal_review_round.py`

**Work:**

- [ ] Both module docstrings: a round is driven through its documentation phase, handed over at `R4` while it is open and then at the first open entry after `R5d`. `observations` hands over what the flow host noticed in the documentation phase too. An answer about the switched-off phase is archived once the phase acted on it.
- [ ] `test_terminal_review_round.py`, a round with `phases.docs` on: the call that sees the gates pass hands out the survey's agent. Then the writer, the reviewer, the reviser and the `INDEX`'s writer go out one by one, each with its heartbeat, and the last call ends in `next: R5s`.
- [ ] The same suite: a survey with nothing to write ends in `next: R5s` in the call that takes its return. A failed survey, a skipped document and a refused document commit each give a `note:` that names the cause, and the round goes on. The phase found off, a refused tick of `R5d`, a held push and a change of the user's in the target list are each asked, and the answer goes on in the same round.
- [ ] Cases of this suite that ended in `next: R5d` go on to the documents or stop before them. Their other expectations stay.

**Verification:**

- Every heartbeat, `next:` value, question title and `note:` is a literal.
- `returned` with the token of an earlier step exits `1` during the documentation phase and changes nothing.
- `git grep -nE "passed gates|after .?RG" -- devscene-flow-host/src/devscene_flow_host/commands`: each hit agrees with the hand-over after `R5d`.

**Deviations from plan:**

- No case of `test_terminal_review_round.py` ended in `next: R5d`: its planted round has `phases.docs` off, so `R5d` is `[-]` and those cases end in `next: R5s`, as before. The one expectation that changed is the whole output of a passed round, which now also has `note: phase user_review_docs_survey: resolved`.

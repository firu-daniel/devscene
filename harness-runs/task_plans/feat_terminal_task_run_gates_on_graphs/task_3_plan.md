### Task 3 — Let a typed call end with no agent out

**Goal:** `TerminalDrive` can end a call at a step that waits for a process instead of an agent, and the next `returned` call goes on at that step before it honours a STOP.

**Where this task stops.** It changes the drive alone. Task 7 calls the new method when a gate round is still running, and Task 9 prints the action.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/terminal_drive.py`
- `devscene-flow-host/tests/test_terminal_drive.py`
- `devscene-flow-host/tests/test_terminal_record.py`

**Work:**

- [ ] Add the exception `WaitNeeded(Exception)`. Its message is one line that says what the run waits for. It passes through GraphScene's run loop as `AgentsNeeded` does.
- [ ] Add `TerminalDrive.hold_wait(flow, state)`: it forgets the finished step as `abandon` does, then writes a record with a new step token, an empty `handed_out` and `state` as its row state. The settled members of the step before must not reach the record: restored, they would count as answers still to take.
- [ ] A drive built over a record with an empty `handed_out` owes a wait. `resumes(flow)` is true for its flow. `signals` answers no STOP and no PAUSE until the row calls the new `wait_taken()`. Without that, a STOP placed between two calls would halt the walk before the step that ends the running round.
- [ ] The dispatch counter, the replayed results and `pending()` stay as they are: a wait counts as no dispatch.
- [ ] Docstring: the new kind of hand-out, and why STOP waits for it.

**Verification:**

- `test_terminal_drive.py`: a wait held and resumed; STOP and PAUSE present at the resume, unseen before `wait_taken()` and seen after it; a wait after a settled agent, whose result does not come back; the next hand-out after a wait, with the next dispatch number.
- `test_terminal_record.py`: a record with an empty `handed_out` is written, read back, and accepted by `refusal_of` with its own step token. It is refused with another token and once the saved walk has moved.
- Every existing case of both files passes unchanged.

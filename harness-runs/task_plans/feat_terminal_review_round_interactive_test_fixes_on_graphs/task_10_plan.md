### Task 10 — Take the hand-over out of the suites' stand-in

**Goal:** Have the stand-in session read only the lines a call can still print, so that a `next:` or a `findings:` line fails the case that meets it.

**Depends on:** Task 9, after which no call prints either line.

**Where this task stops.** It changes how a suite states that the run ended, never what the case plays. A case that expects a hand-over at `R4` belongs to Tasks 11 to 15; this task only removes the field from its assertion.

### Targets

- `devscene-flow-host/tests/terminal_docs_run.py`
- Every file under `devscene-flow-host/tests/` that reads `next_entry` or `findings` of an `Action`. The first search of the verification lists them; `test_terminal_tests_agreement.py`, `test_terminal_round_starts.py` and `test_terminal_docs_phase_interruptions.py` are among them.

**Work:**

- [ ] Remove `Action.next_entry` and `Action.findings`, and the two keys from `read_action`, which already fails on any line it does not know. Correct the docstring.
- [ ] Replace each assertion that an ended run handed no entry over, such as `(action.kind, action.next_entry) == ("done", None)`, with the one on `kind` alone. Where a tuple also holds `summary`, keep that part.

**Verification:**

- `git grep -nE "\.next_entry|next_entry=|action\.findings" -- devscene-flow-host/tests` prints nothing.
- The package's typecheck passes, which finds every use of a removed field.

### Task 14 — Document the typed gates in the flow host's README

**Goal:** `devscene-flow-host/README.md` says how a typed task run takes its gates, and no sentence in it still ends such a run at `C2f`.

**Depends on:** Tasks 1 to 9. **What to describe:**

- The Run gates row is the last row of a typed task run. The drive hands off at an open `E` and again after `G`.
- A typed round starts the run copy's `run-test-suite.sh` without asking the launcher. A call ends with `action: wait` once it is 300 seconds old and the round still runs, and the next `returned` collects it.
- `host/started_round.py` keeps a finished verdict while nothing outside the state directory changed since the start, uncommitted files included.
- `host/gate_units.py` names the units, `host/terminal_gates.py` guards the user's files, and a fresh start publishes and never restores.
- Every fresh `task` drive takes back a test fix's tick that no commit holds while `G` is open.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A task run typed in a terminal.**: the rows, the two hand-offs, the wait, the row's state between two calls, the answers, the edited prompt, the tick no commit holds, and the user's changes for a test fix plan and a test fix. Extend the bullets that hold for reviews instead of repeating them.
- [ ] `## The layers`: the new modules and names in the `host` row, and the new reader in the `records` row.
- [ ] `## What it is`, **The run driver.** and **The Run gates row's fix loop.**: how far `run` and `returned` drive, and that the restore and the launcher belong to a headless drive.
- [ ] `## The command line`: the action `wait` with its lines, and the test-only variable that shortens a call.

**Verification:**

- Each path and symbol the README names exists.
- `git grep -nE "C2f" -- devscene-flow-host/README.md` finds no sentence that ends a typed task run there.
- The paragraphs on a user-review round's Run gates keep their text.

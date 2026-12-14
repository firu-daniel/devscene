### Task 12 — Record work redone after a resume, and reword the halts every phase shares

**Goal:** Add one entry when a resumed drive redoes work the last one did not commit, and stop a kill switch or a STOP in a later phase from being headed as a planning problem.

**Depends on:**

- Task 8, `Observations.put(key, category, problem, evidence, cost)`.
- Task 11, `Observations.interrupted()`: the `<node> (<agent>)` sessions still running when the last drive was killed, `()` otherwise, set by `start()`.

**What counts as redone work.** Two facts, both seen at the start of a drive: a session the last drive left running, which is dispatched again, and uncommitted files the drive start's restore put back or removed (`host/drive_start.py` → `prepare_drive`, `restored: <t> tracked, <u> untracked`). A plain pause at a unit boundary gives neither, so it makes no entry. Only the drive's first `prepare_drive` counts, whether or not its restore changed anything: a later row's restore follows work this same drive did.

**Where this task stops.** The other counted conditions are Task 16's. `host/loop_exits.py` already names its row in every heading and is not edited.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/observations.py`
- `devscene-flow-host/src/devscene_flow_host/host/drive_start.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_exits.py`
- `devscene-flow-host/tests/test_observations.py`
- `devscene-flow-host/tests/test_drive_start.py`
- `devscene-flow-host/tests/test_run_exits.py`
- `devscene-flow-host/tests/test_run_driver_command.py`

**Work:**

- [ ] **The entry.** One `flow-efficiency` entry per drive, `Work was redone after a resume`, put under one key. `start()` puts it when `interrupted()` is not empty, its evidence `still running when the last drive was killed: <sessions>`. `Observations.note_restore(line: str | None)` acts on its first call in a drive only: a line is added to that evidence as `; <line>`, or makes the entry alone, and `None` adds nothing. Every later call does nothing, also when the first was `None`. The entry's cost is `the uncommitted work is done again`.
- [ ] **The restore.** `prepare_drive` calls `note_restore` every time it gets past the publish: with the script's line when the restore changed something, and with `None` when it changed nothing or was skipped for `keep_walk`. `start()` runs before any row, so the order is fixed. The docstring says so; that docstring also says the restore may run once per row.
- [ ] **The headings.** `run_exits.KILL_SWITCH_PROBLEM` becomes `The global kill switch ended the run` and `STOP_PROBLEM` becomes `A STOP file ended the run`: the setup, Run gates, statistics and observations rows reach both through `act_on_exit`. The other headings there belong to the planning row alone and stay.
- [ ] **The tests.** A changed restore after a kill gives one entry with both facts; either fact alone gives one entry. Two changed restores in one drive give one entry, holding the first line only. An unchanged first restore followed by a changed one gives no entry, and so does a first start that kept the walk followed by a changed restore; both go through `prepare_drive` with one `Observations`. A clean resume gives none. The suites that quote the two headings follow.
- **Deviations from plan:**
  - **Assumption:** several interrupted sessions are joined with `, ` in the entry's evidence, since `; ` separates the two facts; reversible, as it is wording in one constant's use.

**Verification:**

- The four edited test files pass.
- `git grep -n "ended script-driven planning" -- devscene-flow-host` prints nothing.

### Task 15 — Describe the statistics row in the flow host's README

**Goal:** Bring `devscene-flow-host/README.md` up to the eight-row table and the new row's behaviour.

**Depends on:**

- Tasks 9, 10 and 11, which added `host/row_walk.py`, `host/statistics_step.py` and `host/statistics_run.py`.
- Task 12, which put the graph under checks 10, 11, 12 and 14.
- Task 13, which added `STATISTICS_PHASE`: the flow `task_branch_statistics`, owning `Ds` (`records/ledger.py` → `STATISTICS_ENTRY`), narrating `[stats-drive] `.

Read those modules' docstrings before writing; the README states nothing they do not.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **The phase table.** Add the row after the Run gates row. State its resolved check: `Ds` is resolved and no saved walk sits at one of its function nodes. The hand-off sentence becomes: after a `pass` the drive writes the statistics and hands off `Do`; it hands off `Dd` first when the docs entry is open, and `G` only on `in-session`. Give `Dd` beside `E` as an entry the driver does not own that is handed off before a row runs.
- [ ] **The module list.** In the `host` bullet of the module overview, add the three new modules with one clause each. Say there that a failed writer or a refused statistics commit is logged and ticked, and that only a refused tick parks.
- [ ] **The checks.** Check 15's list of ids and graphs gains `Ds` and `task_branch_statistics`. Check 11 names `STATISTICS_FUNCTIONS`. Check 14 names `tick_statistics`, and says why `commit_statistics` owes no `landed_wrong` park.
- [ ] **The log.** The run-log bullet and the `--log` row gain the `[stats-drive] ` prefix.

**Verification:**

- `grep -n "hand-off is therefore" devscene-flow-host/README.md` shows the new hand-off.
- Every place that lists the rows' prefixes also lists `[stats-drive] `: compare `grep -n "gates-drive" devscene-flow-host/README.md` with `grep -n "stats-drive" devscene-flow-host/README.md`.

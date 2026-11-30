### Task 6 — Document the driver's stop line and the watcher's archive at a stop

**Goal:** Bring the developer documents that state the driver's answer to the watcher into line with what Tasks 1 and 4 built. A clean stop may carry a second `consumed:` line, and the watcher archives the pairs that line names before it classifies the stop, as it already does on a hand-off.

**Depends on:** Task 1 and Task 4.

- **Task 1:** on exit `3`, `cli/templates/scripts/autonomous-watcher.sh` → `planning_driver_run` reads an optional second line `consumed:` + ` <i>…` (digits and spaces only). It archives each named pair under `answered/` and drops those indices from the record's `resumed_for_index` and `launch_answered_set`, before `classify_run_exit` runs. With the line absent or unreadable, it archives nothing.
- **Task 4:** the driver's exit-`3` stdout is `stopped: <kind>`. Only when the drive delivered answered pairs to a writer (a writer dispatch whose result the walk took) does a second line, `consumed:` with ` <i>` per index, follow. `devscene-flow-host/README.md` → `## The command line` now states this.

**Where this layer stops.** Prose only. It cites the module docstrings and the README section the earlier tasks edited, and restates no more of the contract than each sentence needs.

### Targets

- `docs/watcher.md` — the script-driven planning paragraph that opens **The sequence: three sessions in one launch subshell.** and the driver exit table's `3` row.
- `docs/flow-graph-walker.md` — the **Its answer to the watcher.** bullet.

**Work:**

- [ ] `docs/watcher.md`:
  - in the **The sequence: three sessions in one launch subshell.** paragraph, change its last sentence (*"On the hand-off the watcher archives exactly the answered pairs the driver appended to a writer's prompt and drops them from the record's consumed set; every other pair is the engine session's, archived by `classify_run_exit` as on any run."*) so that it covers the hand-off **and a clean stop**: on a stop, the pairs the driver's second `consumed:` line names, which are the pairs it delivered to a writer. Add that this is what keeps a pair a paused drive consumed from reaching a later launch, since `classify_run_exit` archives nothing on a pause;
  - in the driver exit table's `3` row, extend the stdout cell to the optional second line and the watcher-action cell to *"archives the pairs that line names, then `0`"*, keeping the rest of each cell as it is.
- [ ] `docs/flow-graph-walker.md` → **Its answer to the watcher.**: change *"`3` with `stopped: <kind>`"* to *"`3` with `stopped: <kind>` and, when a writer was delivered answered pairs, a second `consumed:` line"*. Keep the citation `(commands/planning_driver.py` → the module docstring`)`.

**Verification:**

- Re-run the story index's `## Scope register` derivation entry 1 verbatim. Every file it prints is either one of this task's or Task 4's targets, or a `no-change` row of the register. The output is ⊆ the register rows.
- The literals in both pages, `stopped: <kind>` and `consumed:`, match `devscene-flow-host/README.md` → `## The command line` and `cli/templates/scripts/autonomous-watcher.sh`'s header byte for byte.
- No sentence in either page describes the self-adopted `scripts/` copy as already carrying the fix. That copy is re-rendered after merge (story index → `Manual setup required:`).

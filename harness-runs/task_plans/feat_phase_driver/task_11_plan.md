### Task 11 — Update the flow host's README for the run driver

**Goal:** Make `devscene-flow-host/README.md` describe the package as it now stands. Today it names `devscene-planning-driver`, `commands/planning_driver.py`, `read_max_total_dispatches` and a resume that loses its counter. It should instead describe:
- the run driver;
- the phase table;
- the graph-change gate;
- the session cap dropped;
- a rebuilt walk that keeps its loop budget.

**Depends on:**
- **Task 10:** `devscene-run-driver`, which replaces `devscene-planning-driver` with no alias. `--engine <engine>` is required. Status `0` prints `consumed: …` then `next: <entry|done>`, `3` prints `stopped: <kind>` (`park`, `pause`, `undelivered`, `stop`, `kill-switch`), and `2` is a fault on stderr as `run-driver: <cause>`, a `graph_stop` included. The planning row narrates `[plan-drive] ` and the driver itself `[run-drive] `. `records/core_limits.py` is gone, and no session-wide cap is set.
- **Task 9:** `host/engine_run.py` → `run_engine`, with its six steps: the kill switch and STOP; the ledger; the graph gate; the rows, a resolved row skipped with no publish or restore; the same row twice without a tick as a fault; the hand-off to the first open unowned entry or `done`.
- **Task 8:**
  - `host/resume.py` → `rebuild_resume`. A driver start with no writer pairs (a rebuild) seeds the review loop's counter from the round files. It counts from the last fresh budget, which is the latest round with no revision note. A budget the cap already spent restarts at the writer.
  - `round_resume` still seeds nothing. So a start that delivers answers (an extend, including the start after an answered cap park) and `flow-walker.sh`'s `start` begin at 0.
  - `planning_resolved`, and an unreadable saved walk rebuilt.
- **Task 7:** `host/graph_change.py` → `check_graphs`, with two parks:
  - its `graph-hash` change park, answered `continue` or `stop`;
  - its commit-failure park. A ref lock is retried up to three attempts. Any other failed or wrongly landed `graph-hash` commit parks, and any answer re-runs the record-and-commit step alone.
- **Task 6:** `host/phases.py` → `PHASE_TABLES` and check 15 `phase-table`.
- **Task 5:** `records/graph_hash.py` and the ledger's new readers.

### Targets

- `devscene-flow-host/README.md`.

**Work:**

- [ ] **The command line and the layers table.** In the opening description and `## The command line`, replace `devscene-planning-driver` with `devscene-run-driver --engine <engine>` and state its argv and its three statuses as Task 10 fixes them, including the `next:` line. In `## The layers`' `commands` row, `commands/run_driver.py` replaces `commands/planning_driver.py`. Give the `host` row `phases.py`, `graph_change.py` and `engine_run.py`, and the `records` row `graph_hash.py`.
- [ ] **What the package reads, answers and keeps.** In `## What it reads, answers and keeps` (and wherever `read_max_total_dispatches` is described):
  - drop the core's cap reader, and say the driver sets no session-wide dispatch cap while each loop keeps its own;
  - add the `- graph-hash:` ledger line the driver writes;
  - add the phase table and check 15.
- [ ] **Resuming a round.** In **Resuming a round.** and `## Differences from flow-walker.sh`, say a rebuilt walk (a driver start with no writer pairs) seeds its review loop's counter from the round files, counting from the last fresh budget, while `round_resume`, and so every start that delivers answers and `flow-walker.sh`'s `start`, still begins at 0; and that an unreadable or other-version saved walk is rebuilt from the ledger rather than refused. Keep each entry's **Chosen** / **Still open** form, naming the suite it moves.

**Verification:**

- `grep -n 'devscene-planning-driver\|planning_driver\.py\|read_max_total_dispatches\|core_limits' devscene-flow-host/README.md` finds nothing.
- Every module the README now names exists under `devscene-flow-host/src/devscene_flow_host/`, and every status and line it quotes matches Task 10's contract above word for word.

**Deviations from plan:**
- The README's watcher paragraph (`## The command line`, *"The watcher launches it"*) states the launch as `devscene-run-driver` with `--engine task` and the `next:` hand-off, the contract Task 12 lands in `autonomous-watcher.sh` / `harness-run-lib.sh`; at this commit those templates still name the old console script, outside this layer's path.
- Beyond the three Work bullets, sections that named the removed pieces were brought in line too: `## Where a planning walk enters` (the `graph-hash` origin left out of writer pairs, the rebuild / extend split, the lost walk), `## Errors` (`commands/run_driver.py` → `failure`), and the executor's usage-sink line ("the run driver's"). The `**The planning driver.**` paragraph is renamed `**The run driver.**`; its one citation, the `--log` row, was updated; no file outside the README cites it (grep over the repository excluding `harness-runs/`).
- The verification grep forbids the old console-script name, so the "no alias ships" sentence names it as "the console script it replaced".

### Task 12 — The watcher launches `devscene-run-driver --engine task` and reads `next:`

**Goal:** Point the watcher's script-driven launch at the run driver, and make it read the driver's new hand-off line. Also make it run the driver whenever an answered park the driver raised is waiting, not only while planning is pending. A ticked phase whose walk sits at a function-node park, or a graph-change park answered after planning, can then be resumed by the driver rather than handed to an engine session that cannot act on it.

**Depends on:** Task 10, which produces the console script `devscene-run-driver` with this contract.

- **Argv:** `devscene-run-driver --engine <engine> --branch <b> --worktree <w> --main-repo <m> --plugin-dir <p> --flows <f> --log <l> --formatter <fmt> [--plugin-dir-added] -- <agent cli> [<shared session flags>…]`. On this branch only `task` is an engine.
- **`0`:** stdout is exactly two lines, `consumed:` (then ` <i>` per index) and `next: <entry>`, where `<entry>` is a ledger id or `done`.
- **`3`:** `stopped: <kind>` (`park`, `pause`, `undelivered`, `stop`, `kill-switch`), then an optional `consumed:` line. This is unchanged except that `cap` no longer occurs.
- **`2`:** a fault with empty stdout. A `graph-hash` park answered `stop` arrives as this `2`.
- **The console-script entry:** `devscene-flow-host/pyproject.toml` → `[project.scripts]` carries `devscene-run-driver = "devscene_flow_host.commands.run_driver:main"`. Task 10 removed the flow-host suite's `test_the_watcher_launches_the_declared_name`, which read `HR_FLOW_HOST_DRIVER`, and left the pairing check to this task.
- **Parks:** every park the driver writes carries the line `Raised by: <origin> (script-driven planning)`. `devscene-flow-host/src/devscene_flow_host/host/run_records.py` → `RAISED_BY_SUFFIX` owns the suffix.

**What this task does not do.** The self-adopted copies of these scripts under `scripts/` are Task 13's, a catch-all-layer task. The documents of record (`docs/watcher.md` and the rest) are Task 14's. The `consumed:` archive on `0` and `3` and the first-line stop kind already exist (#503) and do not change.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh` — the header's `SCRIPT-DRIVEN PLANNING IS AN OPT-IN PILOT` paragraph (THE SEQUENCE, THE DRIVER'S ARGV, READY), `planning_driver_ready` and `planning_driver_run`.
- `cli/templates/scripts/lib/harness-run-lib.sh` — `HR_FLOW_HOST_DRIVER` and its mirror comment.
- `cli/src/generators/outerLoopScripts.ts` — the comment on the `task_plan_writing.graph.json` row.
- `cli/templates/scripts/run-analytics.sh` — its header comment naming the driver.
- `cli/README.md`, `cli/templates/scripts/README.md` — the sentence naming the driver.
- `cli/test/watcher-planning-driver.test.mjs`, plus any helper under `cli/test/helpers/` that plants the fake driver by its console-script name. Also the comment lines naming the driver in `cli/test/outer-loop-scripts.test.mjs` and `cli/test/run-analytics-node-overlap.test.mjs`.

**Work:**

- [ ] **The console script.** `harness-run-lib.sh`: set `HR_FLOW_HOST_DRIVER='devscene-run-driver'`. Its mirror comment names `devscene-flow-host/pyproject.toml` → `[project.scripts]`, the run driver's entry.
- [ ] **The launch and the hand-off.** `autonomous-watcher.sh` → `planning_driver_run`:
  - add `--engine task` to `driver_args`;
  - on status `0`, accept exactly a first line `consumed:` (digits and spaces after it, screened as today) and a second line `next: <entry>`, where `<entry>` matches `[A-Za-z0-9.]+` or is `done`. Anything else is a failed run, logged as today;
  - after archiving the consumed pairs, `next: done` returns `0` without `engine_pipeline`, so `classify_run_exit` reads the finished ledger. Any other entry launches the engine session as today. The log line names the entry: `planning driver handed off '<branch>' at <entry> (archived …)`.

  Leave the status-`3` branch as it is.
- [ ] **Readiness.** `planning_driver_ready`: today it is ready only when the ledger is absent or its first phase is pending. It becomes ready also when the branch's clarifications directory holds a top-level `question_<n>.md` with its `answer_<n>.md`, whose `Raised by:` line ends in ` (script-driven planning)`. Read the directory as `planning_driver_run` already walks it. Keep every other readiness test and its reason text. Declare the suffix literal, in the header, as a mirror of `run_records.py` → `RAISED_BY_SUFFIX`. Update the header's THE SEQUENCE, THE DRIVER'S ARGV and READY to the new argv, statuses, `next:` line and readiness.
- [ ] **The other names of the driver.** In `outerLoopScripts.ts` (comment only), `run-analytics.sh` (header comment only), `cli/README.md` and `cli/templates/scripts/README.md`, name the run driver `devscene-run-driver` in place of `devscene-planning-driver`. In the cli README, add that it walks the engine's phase table.
- [ ] **The suite.** `cli/test/watcher-planning-driver.test.mjs`:
  - the fake driver is planted as `devscene-run-driver`;
  - a case asserts the argv carries `--engine task`;
  - a hand-off of `consumed: 2` / `next: A` archives pair 2 and launches the engine session;
  - `next: done` archives and launches no engine session;
  - a `0` with only the `consumed:` line is a failed run;
  - **the console-script pairing, taken over from Task 10:** a case reads `cli/templates/scripts/lib/harness-run-lib.sh` and `devscene-flow-host/pyproject.toml` as tracked files. It asserts that the `HR_FLOW_HOST_DRIVER='<name>'` line's `<name>` is the `[project.scripts]` key whose value is `devscene_flow_host.commands.run_driver:main`. Its failure message says to edit both together;
  - with phase 1 of the ledger `done` and an answered `question_<n>.md` whose `Raised by:` line is `<a function node id of cli/templates/scripts/flows/task_plan_writing.graph.json> (script-driven planning)`, the driver is launched. Without that pair, it is not.

  Update the two comment lines in the other suites named under Targets.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes, with every new case run.
- `git grep -n 'devscene-planning-driver' -- cli` finds nothing. `cli/test/outer-loop-scripts.test.mjs`'s list of retired bash libraries (`lib/planning-driver-lib.sh` and the rest) names files rather than the console script, and stays.
- The watcher parses exactly Task 10's two-line `0` contract, which guards the story index's second `Top risks:` entry.

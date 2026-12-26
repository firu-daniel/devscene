### Task 15 — Document the typed closing steps in the flow host's README

**Goal:** `devscene-flow-host/README.md` says how a typed task run takes its closing steps and its end-of-run checks, and no sentence in it still ends such a run's drive at `Dd` or says that it keeps no observations.

**Depends on:** Tasks 1 to 8. **What to describe:**

- The drive runs the engine's whole table. The call that ends the documentation phase goes on to the statistics writer, the later steps start no agent, and `end_drive` follows the last one. The one hand-over is at an open `E`.
- One typed `run` with its `returned` calls is one drive of `Observations`. Until the observations step they are held in the record under the main checkout's log directory, the one a headless run of the branch uses. `host/terminal_observations.py` → `end_call` decides at the end of each call whether they are committed, when `HEAD` holds `Do` resolved, or only held. The drive numbers its sessions itself, not by the dispatch counter. The session's notes of the interactive tests come from `SESSION_OBSERVATIONS`.
- `host/closing_files.py` tells the user's changes in the four closing files from the run's, by `HEAD`, the file's form and a record of digests. `host/terminal_closing.py` asks before a function touches one. The statistics row asks before its walk starts.
- The end-of-run step leaves the run's own leftovers out of its question, the run reports record included. `NodeSessions` notes that record's digest when it adds a report, on both routes.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A task run typed in a terminal.**: the rows, the single hand-over, the observations, the user's changes, the end. Extend the bullets that hold for the documentation phase instead of repeating them.
- [ ] `## The layers`: the new modules in the `host` and `records` rows.
- [ ] `## What it is`, **The run driver.** and what the host writes: the new record, the observations record's second writer, and that a headless drive takes over a session's notes and record.
- [ ] `## The command line`: the `done` row's keys on `task`, and how far the two verbs drive. **`TerminalExecutor`** and `## Differences from flow-walker.sh` where they name the last row.

**Verification:**

- Each path and symbol the README names exists.
- `git grep -nE "after .Dd.|until .Dd.|keeps no observations" -- devscene-flow-host/README.md` finds no sentence that ends a typed task run at `Dd` or denies it observations; a docs catalog run still keeps none.
- What the README says of docs catalog runs and user-review rounds keeps its text.

**Deviations from plan:**

- `.claude/context/devscene-flow-host.md` → `## Errors` still says `run` and `returned` drive the task engine "until the ledger's `Dd` is resolved" and hand over "at the first open entry after `Dd`". That file is outside this layer's path, and no task file of this plan names it, so it was left unchanged.

### Task 15 — Document the terminal task run in the flow host's README

**Goal:** `devscene-flow-host/README.md` says what a task run typed in a terminal runs through this package, what it keeps on disk, and where it differs from a docs catalog run.

**Depends on:** Tasks 1 to 7 for the behaviour. It ships after the `cli` tasks because it cites `cli/templates/scripts/flow-walker.sh` as they leave it.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] `## What it reads, answers and keeps`: next to **A docs catalog run typed in a terminal.**, a paragraph for a task run. It covers the setup row and the planning row alone, the hand-off at the ledger's first open entry with no end-of-run check, the open interactive-test entry, no observations file, and an edited task prompt screened again before the next agent goes out.
- [ ] The same section: the planning files record at `<stateDir>/.flow_walker_state/planning_files/<percent-encoded branch>.json`, what it holds, how a user's file is told from the run's, and what cannot be told apart. Name `host/planning_files.py` as the owner.
- [ ] The same section: a task run archives only the answers a call used, while a docs catalog run archives every pair answered when the drive began; and a fresh start in a terminal publishes but never restores.
- [ ] `## The command line`: `run` and `returned` take `docs` and `task`; `next:` on `done`; the `graph-change` reason; `user_review` refused. `## The executor` and `## Differences from flow-walker.sh` → **Two more verbs.**: the same facts where they name the docs engine alone.
- [ ] The passage on `tests/test_review_literals.py`: drop the string that test no longer checks in the planning instructions. Name the new suites where the README lists the suites of a terminal run.

**Verification:**

- Each symbol and path the new text names exists: `git grep -n` finds it.
- No sentence of the README still says that only a docs catalog run is driven by `run` and `returned`.

### Task 23 — Document how a task run typed in a terminal runs

**Goal:** The documentation says how a task run typed in a terminal runs, which part of it still follows the session's instructions, and why it was built this way.

**Depends on:** every earlier task. **What to describe:** `/devscene:branch-start-plan-autonomous` calls the main checkout's `flow-walker.sh run --engine task`, then `returned` after each set of agents. The flow host makes the ledger, screens the prompt, has the plan and the UI-test plan written, reviewed and committed, and prints one action per call. At `action: done` the same session goes on with implementation and everything after it, from its instructions, and gets no end-of-run checks.

### Targets

- `docs/cli.md`
- `docs/watcher.md`
- `docs/flow-graph-walker.md`
- `docs/converging-plan-reviews.md`

**Work:**

- [ ] `docs/cli.md` §5: beside **A docs catalog run typed in a terminal.**, an entry for a task run: the command in its own fenced block; what is asked and what ends the run; the user's own changes, with the question about plan files and the screened prompt edit; changing routes; what follows the committed plan; and that a missing environment stops the command, with `bash <scriptsDir>/flow-host-provision.sh` in its own fenced block. The `reason:` table gains `graph-change` and says which reasons a task run has. In the two-families paragraph, correct who runs `flow-walker.sh` and the screen script.
- [ ] `docs/watcher.md`: the script-table rows of `flow-walker.sh`, `prompt-injection-screen.sh`, `flows/task_setup.graph.json` and `flows/task_plan_writing.graph.json`, for who reads and calls them.
- [ ] `docs/flow-graph-walker.md`: a new dated section, `### A task run's start and planning typed in a terminal`, after the docs catalog run's. Each decision with its reason and its cost: only two rows are driven and the session takes the rest; the whole table's graphs are hashed, so either route can take over; a fresh start publishes and never restores; the plan files the user changed are asked about, and what cannot be told apart; an answer is archived once it was used; an edited prompt is screened before the next agent goes out; interactive tests stay open. Then which statements of older entries it supersedes, and what no real session has shown yet, with the suites that hold it until then.
- [ ] `docs/converging-plan-reviews.md`: repoint the one citation of the planning file's `## Override 6 — commit each plan-review round` to `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`. The decision's text stays.

**Verification:**

- Every command an operator types stands in a fenced block, one command per line.
- Each path and symbol the new section names exists, and no older decision's text is rewritten: the new section says what it supersedes.
- `docs/config.md` needs no change: it already says that a task run typed in a terminal gets no end-of-run checks.

**Deviations from plan:**

- `docs/watcher.md` is changed in one place besides the four script-table rows: **Where it runs, by execution mode.** named the docs catalog run as the only typed run that uses the driver's code, so it gained a sentence for the task run.

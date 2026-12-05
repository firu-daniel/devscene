### Task 17 — Record the decisions in the developer documents and re-copy the self-adopted scripts

**Goal:** Record this branch's decisions in `docs/`, the only place a decision of record goes (`.claude/context/conventions.md` → `### Where a new responsibility goes`). Bring every developer document that states the driver's stop kinds or the silent budget continuation in line with the new `budget` stop and `deadline` reason. Then re-copy the three changed outer-loop scripts — the watcher, `remote-run.sh` and the shared library `lib/harness-run-lib.sh` — into this repository's self-adopted `scripts/`, byte for byte.

**Depends on:** Tasks 1–16. What this task records, as built:
- **GraphScene.** `RunSignals.pause_requested(pending)` is handed the pass about to go out; a pause-exempt set is never asked (Task 3).
- **The time check.**
  - The deadline is `HARNESS_JOB_DEADLINE_EPOCH`; unset, empty or not a run of digits means none.
  - The estimates are `DISPATCH_SECONDS` 960, the measured 95th percentile rounded up, and `CALL_SECONDS` 60, an allowance that was not measured.
  - A `BoundaryRule` picks the stopping points: `EverySet` for planning and setup, `UnitBoundary` at `pick` for a loop, budgeting the whole unit.
  - PAUSE is checked before the budget, and a row's first stopping point is exempt (Tasks 4–5).
- **The stop.**
  - The planning row stops with `budget` (Task 6), and the driver prints `stopped: budget`, status `3` (Task 7).
  - The watcher records `pause_reason` `deadline`, keeping `user` when that is already recorded (Task 1). Job mode decides `continue` with no notification and no auto-resume.
  - `remote-run.sh continue` chains it under `DEVSCENE_MAX_CHAIN` (Task 2).
  - A local watcher run never hands the driver the variable (Task 1).
- **The loop.**
  - The shape and routes are those of `devscene-flow-host/tests/entry_loop_graph.py` (Task 12).
  - The unit is the index's first `[ ]` entry; the layer is the `layer` counter.
  - `pick`'s progress guard parks an entry that never ticks (Task 10).
  - The resume rule is `decide_loop_entry`'s (Task 13).
  - `run_entry_loop` and `act_on_loop_exit` are what a phase's item wires (Tasks 14–15).
- **Not built here.** Phase A's graph and row, every other phase's row, and delivering an answered escalation's text to the implementer.

**How this task's implementer reads the conventions.** This is the catch-all `general` task, so read every configured layer's `layers[].conventions` document. The documents describe a change that spans the CLI's templates, GraphScene and the flow host.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/github-run-control.md`
- `scripts/autonomous-watcher.sh`
- `scripts/remote-run.sh`
- `scripts/lib/harness-run-lib.sh`

**Work:**

- [ ] `docs/flow-graph-walker.md` → `## 5. The two drivers`: in *"Status `3` prints `stopped: park|pause|undelivered|stop|kill-switch`"*, add `budget`. Add a new subsection, `### The boundary time check and the per-entry loop`, in the file's dated style, opening `**Decision 2026-12-05 (`feat_entry_loops_budget_stop`).**`. It records every decision listed under **Depends on**, each with its reason as the story index's `## Context` states it.
  - It closes with the three owed real-run checks, named as **not yet run** because no shipped graph walks a loop on this branch: a job stopping before a unit that does not fit and its chained job resuming at that unit; a local run never stopped by the time check; and a unit killed between two layer implementers re-running whole with no leftover files.
  - The `### Item 4` paragraph **Superseded 2026-11-27** is a dated record and keeps its text.
- [ ] `docs/watcher.md`:
  - the run-status table's `paused` row names the `deadline` reason: the driver stopped before a set or unit that did not fit the job's remaining time;
  - the planning-driver stdout row that says *"`stopped: undelivered` also prefixes the `paused` notification"* gains `stopped: budget`, recorded as `deadline` in a job (decision `continue`, silent) and with its notification prefix locally;
  - one sentence states that a local launch never hands the driver `HARNESS_JOB_DEADLINE_EPOCH`, so locally it never fires.
- [ ] `docs/remote-execution.md` and `docs/github-run-control.md`:
  - the lifecycle paragraph's *"A `budget` continuation sends neither notification nor lifecycle comment"* and its **Reason:**'s *"A `budget` pause … sends no `paused`"* each name a `deadline` stop beside it;
  - the job's decision list, wherever it maps reasons to `continue`, gains `deadline`;
  - `docs/github-run-control.md` → **The budget is silent.** says a run the driver stopped before a unit that did not fit the job's remaining time continues the same way, silently.

  The self-pause measurement and **The pause note belongs to the run that wrote it.** keep their text: a `deadline` stop writes its own acknowledged pause note.
- [ ] `scripts/autonomous-watcher.sh`, `scripts/remote-run.sh` and `scripts/lib/harness-run-lib.sh`: copy `cli/templates/scripts/autonomous-watcher.sh`, `cli/templates/scripts/remote-run.sh` and `cli/templates/scripts/lib/harness-run-lib.sh` (Task 1 adds `deadline` to its `hr_remote_status_write` vocabulary) over them byte for byte. Every other self-adopted file is untouched. If `cp` is refused in the session, bring each copy in line with the file tools and rest the byte-for-byte claim on `cmp`, as `feat_setup_ledger`'s Task 9 recorded under its **Deviations from plan:**.
- [ ] Re-run the story index's `## Scope register` command entry verbatim. Every file it prints must already be a register row. Every `change` row must be edited by Task 3, Task 16 or this task, or no longer state the old kinds or reasons.

**Verification:**

- `cmp cli/templates/scripts/autonomous-watcher.sh scripts/autonomous-watcher.sh` , `cmp cli/templates/scripts/remote-run.sh scripts/remote-run.sh` and `cmp cli/templates/scripts/lib/harness-run-lib.sh scripts/lib/harness-run-lib.sh` each exit `0`.
- The register command's output ⊆ the register's rows, with no hits outside the register.
- The new dated subsection names the three owed real-run checks as not yet run, never as measured (`.claude/context/conventions.md` → `## Documents of record`).
  - **Deviations from plan:** `cp` was refused in the session (`Permission to use Bash has been denied because Claude Code is running in don't ask mode`), so each of the three self-adopted scripts was brought in line with the file tools, hunk by hunk from `diff scripts/<f> cli/templates/scripts/<f>`; the byte-for-byte claim rests on `cmp cli/templates/scripts/autonomous-watcher.sh scripts/autonomous-watcher.sh`, `cmp cli/templates/scripts/remote-run.sh scripts/remote-run.sh` and `cmp cli/templates/scripts/lib/harness-run-lib.sh scripts/lib/harness-run-lib.sh`, each run with absolute paths and each exiting `0` with no output.
  - **Deviations from plan:** the scope-register command was run as `git -C <repo_root> grep -lE …` with the register's pattern and pathspecs unchanged, because a `cd` compound was refused in the session; it printed 13 files — `.claude/context/graphscene.md`, `devscene-flow-host/README.md`, `docs/development.md`, `docs/flow-graph-walker.md`, `docs/github-run-control.md`, `docs/remote-execution.md`, `docs/sandbox-verification.md`, `docs/watcher.md`, `graphscene/README.md`, `plugin/commands/branch-answer.md`, `plugin/commands/branch-resume.md`, `plugin/commands/branch-status.md`, `plugin/instructions/autonomous_pause_and_ledger.md` — each already a register row (rows 1–13). Change rows 4, 5, 6 and 8 were edited by this task; row 2 (`devscene-flow-host/README.md` → `## The command line`) already carries `budget` (Task 16) and row 9 (`graphscene/README.md`) already states that `pause_requested` is handed the pending set (Task 3).
  - **Deviations from plan:** `docs/remote-execution.md` and `docs/github-run-control.md` carry no decision list mapping pause reasons to `continue` (probed with `grep -nF "decision \`continue\`"` and `grep -nE "budget"` over both), so the "job's decision list gains `deadline`" sub-bullet had no site; the `deadline` → `continue` mapping is stated in the two lifecycle passages and in **The budget is silent.** instead.

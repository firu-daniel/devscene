### Task 4 — Print the delivered pairs on a stop as a second stdout line

**Goal:** Make `devscene-planning-driver` report, on a clean stop (exit `3`), the answered pairs it delivered to a writer, on the line the watcher reads. A drive that gave pair 2 to a writer and then paused tells the watcher so, and the watcher archives the pair (finding 2).

**Depends on:** Task 1 and Task 3.

- **Task 1** made the watcher (`cli/templates/scripts/autonomous-watcher.sh` → `planning_driver_run`) read this exact contract on exit `3`:
  - line 1, exactly `stopped: <kind>`, `<kind>` one of `STOP_WORDS`' values;
  - line 2, **only when the delivered set is non-empty**, exactly `consumed:` followed by ` <i>` for each index;
  - each line ends with a newline.
  A stop with nothing delivered stays today's single line, byte for byte. Print exactly that, and nothing else, on stdout.
- **Task 3** made `PlanningOutcome.consumed` the delivered pairs: those appended to a writer dispatch whose run returned `Completed`, else `()`. Print it as given. Do not re-derive delivery here.

**Where this layer stops.** The new end-to-end drive cases, a pause after a delivered pair and an undelivered writer, are **Task 5's**, in `tests/test_planning_driver_control.py`, which that task owns. This task's tests are `answer`'s own cases. The `docs/` pages are **Task 6's**.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/planning_driver.py` — `answer` and the module docstring.
- `devscene-flow-host/README.md` — `## The command line`, the exit table's `3` row and the paragraph after the table.
- `devscene-flow-host/tests/test_planning_driver_command.py` — `answer`'s stop cases.

**Work:**

- [ ] `planning_driver.py` → `answer(kind, consumed)`. Leave the hand-off branch unchanged. For a stop, return `STOPPED_STATUS` with `STOPPED_LINE.format(kind=STOP_WORDS[kind]) + "\n"`, followed, **only when `consumed` is non-empty**, by `CONSUMED_LINE + "".join(f" {i}" for i in consumed) + "\n"`. Reuse the two existing `Final`s, `STOPPED_LINE` and `CONSUMED_LINE`. Add no third spelling of either (`.claude/context/devscene-flow-host.md` → `## Shared code and constants`). `_drive` already passes `outcome.consumed` to `answer`; for the `done`, `kill_switch` and `stop_file` kinds it is `()`, so their stops are unchanged.
- [ ] `planning_driver.py` module docstring, the `3` bullet: *"Stdout is exactly `stopped: <kind>` and a newline, then, when the drive delivered answered pairs to a writer (`PlanningOutcome.consumed`), `consumed:`, ` <i>` per index and a newline."*
- [ ] `devscene-flow-host/README.md` → `## The command line`:
  - the exit table's `3` row's stdout cell becomes: *"`stopped: <kind>` (… the kinds as today …), then, only when the drive delivered answered pairs to a writer, a second line `consumed:` with ` <i>` per index: the pairs appended to a writer dispatch whose result the walk took"*;
  - in the paragraph after the table, extend *"`planning_driver_run` maps exit `3` to a stop it classifies from the park, pause or ledger on disk"* with *"after archiving the pairs a second `consumed:` line names"*.
- [ ] `test_planning_driver_command.py` → `test_each_stop_kind_answers_its_status_and_line`: keep every existing `()` row as it is (one line). The one existing stop row with a **non-empty** consumed set, `("kill_switch", (1,), (3, "stopped: kill-switch\n"))`, pins the old rule that a stop never prints `consumed`, and the new rule falsifies it. Rewrite it as the literal `("kill_switch", (1,), (3, "stopped: kill-switch\nconsumed: 1\n"))`. Keep its `(1,)` set rather than changing it to `()`, because `answer` prints whatever set it is given and this row proves that holds for every stop kind. `_drive` passing `()` for a kill-switch stop is covered by the end-to-end `kill-switch` cases, which stay one line. Add rows with a non-empty consumed set: `("pause", (2,), (3, "stopped: pause\nconsumed: 2\n"))`, `("park", (1, 3), (3, "stopped: park\nconsumed: 1 3\n"))` and `("undelivered", (4,), (3, "stopped: undelivered\nconsumed: 4\n"))`, plus a hand-off row confirming the hand-off line is unchanged. Write the expected strings out as literals. Extend the module docstring's *"exactly `stopped: <kind>`"* to the two-line form.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_planning_driver_command.py` passes, run from the repository root as one plain foreground command.
- `git grep -n 'stopped: ' -- devscene-flow-host/tests`: every hit is either a one-line expectation whose consumed set is `()` (a parametrize row with `()`, or an end-to-end drive that delivered nothing), left unchanged because a stop that delivered nothing is byte-identical, or a `test_each_stop_kind_answers_its_status_and_line` row with a non-empty set whose expected string carries the `consumed:` line, the rewritten `kill_switch` row included. No hit pairs a non-empty consumed set with a one-line expectation.
- The README row and the module docstring state the same contract Task 1's watcher header states, word for word on the literals `stopped: <kind>` and `consumed:`.

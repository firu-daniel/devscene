### Task 7 — Take back a tick that no commit holds, on both routes

**Goal:** A run killed between a tick and the commit that should hold it does that task, review or finding again when it is continued, headless or in a terminal. Today a headless run continued after a headless one takes the tick for done.

**What exists.** `host/engine_run.py` → `_run_start` reopens such ticks in two cases only: the ledger's `A` in a terminal drive, and `A` with the story index in a headless drive that takes over from a session (`host/task_files.py` → `moved_the_walk_last`). `host/fix_item_entry.py` → `reopen_uncommitted_tick` reopens ledger entries open in `HEAD`, and `host/set_aside.py` → `reopen_index_ticks` returns an index to `HEAD` when the two differ in ticks alone.

**Depends on:** Task 3, which leaves `moved_the_walk_last` in `host/task_files.py` for this task to remove.

**Where this task stops.** Only the rows from the implementation to the skeptic review's fixes are covered. The Run gates' test fixes and every later entry stay as they are, since the task prompt allows no other change to a headless run. A user-review round already reads what is finished from `HEAD`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/fix_item_entry.py`
- `devscene-flow-host/src/devscene_flow_host/host/task_files.py`
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_fix_item_entry.py`, `devscene-flow-host/tests/test_task_files.py`

**Work:**

- [ ] `fix_item_entry.py`: `reopen_uncommitted_tick` gains a keyword for the marks it reopens, by default today's two, `[x]` and `[-]`.
- [ ] `engine_run.py`: on the `task` engine, every fresh drive with a ledger, headless or not, first reopens each ledger entry a `LOOP_ROWS` row owns (its `ledger_entry`, its generator's `review_entry` and its meta-review's `entry`), `[x]` alone, then each row's index through `reopen_index_ticks`. This comes before the graph-change gate, since the gate and the setup row commit the ledger as it is on disk. A `[-]` is left: an operator corrects a wrongly seeded parity entry by hand that way.
- [ ] The entries and the indexes are read from `LOOP_ROWS`, never listed a second time. `moved_the_walk_last`, its import and its cases go.
- [ ] The docstrings of the three modules state the rule in place of the old one.

**Verification:**

- `test_engine_run.py`, headless, each with the tick on disk and not in `HEAD`: a task's in the story index, a finding's in a review index, `A`, `A2g` and `C2f`. The implementer or reviewer goes out again, the tick lands in its own commit with its literal subject, and no ledger-creation commit holds it.
- An uncommitted `[-]` at `A1.5g` and `A1.5f` stays, and an uncommitted `[x]` at `G` stays, on both routes.
- An index that differs from `HEAD` in more than ticks is left as it is.
- The case that keeps an `A2g` ticked on disk alone in a terminal drive now uses `E`, an entry after the last review.

**Deviations from plan:**

- Two files outside the targets each have one docstring passage corrected, since this change made it false: `host/set_aside.py` (its opening said only a typed run takes back a tick) and `tests/test_terminal_implementation_interruptions.py` (it said a headless run does not).
- `devscene-flow-host/README.md` and `docs/flow-graph-walker.md` still name `moved_the_walk_last`. Tasks 13 and 20 own those passages.

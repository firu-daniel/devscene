### Task 12 — Document the typed implementation in the flow host's README

**Goal:** `devscene-flow-host/README.md` says how the flow host drives a typed task run up to the tick of `A`, and how it keeps the user's files apart.

**Depends on:** Tasks 2 to 7, which own the behaviour. Each module's docstring owns its rule; the README says how the parts work together.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A task run typed in a terminal.**: the call runs the setup, planning and implementation rows, and hands off at the first open entry after `A`. Correct each item that says the committed plan is the end, among them **The rows.**, **The hand-off.**, **A fresh start publishes and never restores.** and **An edited task prompt.**
- [ ] A new item beside **The user's changes to the plan files.**, on the files of a task: the record and its place (`host/task_files.py`), how the user's files, the task's and the shared ones are told apart, what follows at `pick` and at `commit`, `--leave-out`, the copies `host/set_aside.py` keeps, and what cannot be told apart, as that module's docstring lists it.
- [ ] The row's state between two calls, why the terminal record holds the walk's stamp and not its digest alone, and which answers a call archives.
- [ ] `## The layers`: the `host` row's list of names gains the public names of `host/task_files.py`, `host/set_aside.py`, `host/terminal_loop.py` and `host/screened_prompt.py`, `saved_walk_stamp` and `resumed_loop_entry`; `PromptEdited` moves to its new module there and in **An edited task prompt.**
- [ ] `TerminalExecutor`'s paragraph, `## The command line` → **The verbs of a run typed in a terminal**, the entry **Two more verbs.** under `## Differences from flow-walker.sh`, and the paragraph on a loop row's drive start, where each speaks of what a typed task run covers.

**Verification:**

- `grep -n "committed plan" devscene-flow-host/README.md` finds no sentence that ends a typed run there.
- Every path and symbol the changed text names exists.

### Task 20 — Update the maintainer notes on the instruction files

**Goal:** `docs/instruction-files.md` tells a maintainer which files a change to the gates reaches now that the flow host runs them in a typed task run.

**Depends on:** Tasks 9, 16 and 17. The facts: the orchestration fork runs the core's Phases E and D. Phase G of the core serves the semi-autonomous flow and the user-review flows as steps, and every autonomous task run as the source of the prompts. The fork binds `<park_answer_lookup>` to `none`. `flow-walker.sh` prints a new action, `wait`, which `terminal_walk.md` handles.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] The paragraphs on the three autonomous forks and on family 2: where the session's part starts and stops, and what Phase G of the core is for.
- [ ] The bullets on who runs a row of the unit loop: row `G.4` of a task run is the flow host's on both autonomous routes, so a change to it or to how G.1 starts the gates also reaches `host/fix_loop.py`, `host/gate_round.py`, `host/terminal_gates.py` and both copies of `task_run_gates.graph.json`.
- [ ] `## 4. The ledger and the pause protocol` and ``### The `## Run mode` block``: who keeps the ledger, and until when, in a typed task run: the flow host to `C2f`, the session for `E`, the flow host for `G`, the session from there on.
- [ ] The notes on `flow-walker.sh`'s printed lines and on the Phase G answer lookup: the new action, and which fork still states the lookup.

**Verification:**

- Every path, symbol and heading the changed paragraphs name exists.
- `git grep -n "C2f" -- docs/instruction-files.md` finds no sentence that gives a typed task run's session the gates.
- The lists of citers in `## 1. Who cites each shared module` match a fresh grep for each module Tasks 16 and 17 changed.
- The tree guards this file selects pass, each run through the single-file command.

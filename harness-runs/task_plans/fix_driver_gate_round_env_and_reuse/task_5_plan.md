### Task 5 — Record the gate round's environment, reuse and kept logs in the developer docs

**Goal:** Make the developer docs and this repository's own lane README say what the gate round now does, with the decision dated and the cause of the repeated rounds recorded.

**Depends on:**

- Task 1: `run-test-suite.sh` reuses a label's finished verdict while nothing outside the state directory has changed since, commits to the state directory included. A new run of a label first moves the finished earlier run to `<state_dir>/test_run_logs/<sanitized branch>/replaced/<label>.<n>.log`, `.verdict` and `.commit`. Untracked device placeholders of the `bwrap` sandbox no longer count as a dirty tree.
- Task 2: `cli/templates/state-dir/test_run_logs/README.md` describes that, and this task copies it.
- Task 4: `host/run_gates_run.py` → `run_gates_row` starts the launcher with `session_env(environ, venv=…)`, so the flow host's Python variables do not reach the gates.

**Where this layer stops.** Documentation only. The self-adopted scripts and flow-host copy under `scripts/` are not edited: the owner re-renders them after merge. This is the `general` layer, so `.claude/context/conventions.md` → `## Documents of record` applies: earlier decisions and their dates stay, and the new one is added beside them.

### Targets

- `docs/flow-graph-walker.md` — `### Phase G — the Run gates row`.
- `docs/watcher.md` — the `run-test-suite.sh` row of the scripts table.
- `harness-runs/test_run_logs/README.md` — this repository's copy of the template.

**Work:**

- [ ] `docs/flow-graph-walker.md`: after the decisions of the **Changed 2026-12-11 (`feat_driver_test_fix_plan`).** paragraph and before **Not yet run.**, add **Changed 2026-12-12 (`fix_driver_gate_round_env_and_reuse`).** with three decisions, each with its reason.
  - The gates start without the flow host's Python environment. **Reason:** with it, the `devscene-flow-host` tests imported the main checkout's flow host, so a round could fail for a failure the branch did not have.
  - A finished verdict stays reusable across commits that touch only the state directory. **Reason:** the driver commits its improvement observations at the end of every drive, so the same round entered again ran the whole suite again. The two land together, because with the reuse alone a false `fail` would be collected again instead of corrected.
  - A replaced run's log and verdict are kept. **Reason:** one earlier failure could not be diagnosed, because the second run overwrote its log.
- [ ] `docs/flow-graph-walker.md` → **Not yet run.**: where it says of the *Chore run gates round end best effort* run that round 1's whole suite ran again and *"the cause is not established"*, state the cause: the observations commit moved HEAD, and the reuse then required the same commit. Add, as reported by this branch's task prompt, that on *Feat driver test fix plan* the driver's run failed gate 13j on import errors naming the main checkout's flow host while the engine session's run passed it, with only an observations commit between them. Keep the rest of the paragraph. Add to its *Still owed* list: a driver round whose verdict a later drive or the engine session collects after the observations commit, on macOS and on a bubblewrap host.
- [ ] `docs/watcher.md` → `run-test-suite.sh` row: replace *"where a run of its label finished on the current commit with nothing changed outside the state directory since"* with *"where a run of its label finished and nothing outside the state directory has changed since"*. Add that a run replacing a finished one keeps that run's log and verdict under `replaced/` in the same lane.
- [ ] `harness-runs/test_run_logs/README.md`: copy `cli/templates/state-dir/test_run_logs/README.md` over it byte for byte.

**Verification:**

- `cmp cli/templates/state-dir/test_run_logs/README.md harness-runs/test_run_logs/README.md` exits 0.
- `git grep -nE "finished on the current commit|cause is not established" -- docs/watcher.md docs/flow-graph-walker.md` prints nothing.
- Re-run the story index's scope-register derivation entries A, B and C. Every file they reach has a row in the register, and no hit in a `change` row still says the reuse needs the same commit.

**Deviations from plan:**

- The plan keeps the rest of **Not yet run.** unchanged. Its opening *"Two runs have walked this row, and neither walked G.2 or G.3 on the driver"* became *"The runs named here walked this row, and none walked …"*, because the *Feat driver test fix plan* run the plan adds makes a third.

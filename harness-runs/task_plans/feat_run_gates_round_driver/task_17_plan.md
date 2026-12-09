### Task 17 — Record the Run gates row and the first driver walk of row C2 in `docs/`

**Goal:**
- Record the decisions of record for the Run gates row in `docs/flow-graph-walker.md`, each with its reason, in the form the earlier rows' sections use.
- Record the first real driver walk of row C2.
- Restate the watcher's launch rule and sequence, and the gate launcher's forms, in `docs/watcher.md`.

**Depends on:** Task 14, which puts the row in the table, and Task 1, which adds `--stop`. The facts this task records are these.
- **The row.** `PHASE_TABLES["task"]` gains `RUN_GATES_PHASE`, flow `task_run_gates`, owning `G`, narrating `[gates-drive] ` (`devscene-flow-host/src/devscene_flow_host/host/phases.py`). Its graph is `cli/templates/scripts/flows/task_run_gates.graph.json`, with function nodes `resolve`, `gates`, `flip` and `push`.
- **G.0.** It is `host/gate_rounds.py` → `resolve_gate_round`. Its `answer` and `fix` arms hand off at `G`.
- **The round.** `host/gate_round.py` → `run_gate_round` runs the main checkout's `launch-sandboxed-gates.sh <worktree> <label>`, never a run-copy script. It waits on the lane through `records/gate_lane.py` → `read_gate_lane`, polling every 5 s and narrating a `pending` line each 60 s. STOP and the kill switch end the wait and leave the round running. A PAUSE runs `launch-sandboxed-gates.sh --stop` first. A `no run in flight` read relaunches once, and a second one parks.
- **The launcher.** `--stop` finds the supervisor in the process table, never in a lane file, and sends `TERM` to its process group. The supervisor sweeps its placeholders on `TERM`.
- **Its answers.** `in-session` hands off at `G`. `pass` ticks `G`, then pushes. `fail` hands off at `G`.
- **The exemption.** The round is exempt from the boundary time check by its registration, `host/run_gates.py` → `RUN_GATES_EXEMPT`, read by `host/time_budget.py` → `EverySet(…, exempt=…)`.
- **The engine.** A row's hand-off at its own open entry returns at once. No row runs while an earlier open entry that no row owns (`E`) precedes it.
- **The watcher.** `PLANNING_DRIVER_REVIEW_ENTRIES` ends `… C2g C2m C2f G`. Its all-done reason is `the ledger's planning, Phase A, the implemented-branch reviews, the branch review, the skeptic review and the Run gates phase are all done, so none is pending`.

**Where this layer stops.** This is the catch-all layer's share: documents of record under `docs/`. Every recorded text stays: a new dated **Changed** or **Decision** paragraph is added after the dated ones, never in place of them. No figure is recorded (`harness-runs/lessons.md` → *"A wall-clock figure in a document of record is never one a run measured inside its own session"*). This branch's own drive is recorded by hand after it runs, never here as a unit's evidence.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`

**Work:**

- [ ] **`docs/flow-graph-walker.md` — the table and the launch rule.**
  - After **The phase table.**'s **Changed 2026-12-08 (`feat_skeptic_review_driver`)** paragraph, add **Changed 2026-12-09 (`feat_run_gates_round_driver`).** The `task` engine has seven rows, the seventh `task_run_gates`, owning `G`, narrating `[gates-drive] `. Add the two engine rules, citing `host/engine_run.py` → `run_engine`.
  - After the launch rule's last dated **Changed** paragraph, add the same date's paragraph: the ready test also takes `G`, with the new list and the new off reason quoted exactly.
- [ ] **`docs/flow-graph-walker.md` — `### Phase G — the Run gates row`**, a new section after `### Phase C2 — the skeptic review row`. Open with **Decision 2026-12-09 (`feat_run_gates_round_driver`).**, then one bullet per decision, each with its **Reason:**
  - **One function-only row.** G.0 and G.1 move; G.2–G.4 stay the engine session's until **Test fix plans on the driver**.
  - **Who runs the gates.** The main checkout's launcher, and on `in-session` the engine session. A node session issuing the run form needs a new agent, and a driver-applied OS sandbox is unmeasured, so neither was taken. Gates never run unsandboxed.
  - **The wait is host code over the lane.** The driver may not run the run copy's `--wait`. The `pending` line keeps `check_stalled_runs` from reading a 40-minute wait as a hang under `STALL_KILL_SECS`.
  - **A PAUSE stops the process group** (decided 2026-12-01), through `--stop`, with the `TERM` sweep and the one relaunch.
  - **The gate round is exempt from the time check** (decided 2026-12-06): a round takes 10, then 20, then over 40 minutes in this repository and seconds in another adopter. The mark is a registration, not a node property, so GraphScene and the graph format are unchanged. A stop mid-round is the hosted self-pause backstop's. Revisit once a measured estimate exists.
  - **The gate round is its own term**, kept apart from a review's `round` and `gate` (decided 2026-12-01).
  - **Every route but `pass` hands off at `G`.** On `fail`, the session's G.1 collects the same verdict through the launcher's reuse.
  - **No row runs past an unowned open entry**, so QA's `E` runs first.
  - **The hand-off is now `D` after a `pass`, or `G` otherwise.**

  Close with **Not yet run.** No drive has walked this row. Owed by hand: a real `bwrap` round in a GitHub job; a PAUSE mid-round on a bubblewrap host; a macOS `in-session` hand-off. The behaviour is held by the flow host's suites and `cli/test/launch-sandboxed-gates.test.mjs`, with the launcher and agent runner stubbed.
- [ ] **`docs/flow-graph-walker.md` — the real-run records.**
  - In `### Phase C2 — the skeptic review row` → **Not yet run.**, replace *"No drive has walked this row on the driver yet."* with the record: the *Feat headless qa skip* run (`feat_headless_qa_skip`, PR #565) was the first driver walk of row C2, a clean `PASS` with no findings and no questions. Evidence: its `[skeptic-drive] C2: the skeptic review passed with no findings; no index to walk` log line, and its `chore: Flow progress C2g for feat_headless_qa_skip`, `… C2m …` and `… C2f …` commits. No figure. Keep the paragraph's other sentences.
  - In `### The boundary time check and the per-entry loop` → **Not yet run.**, add that the checks apply to the Run gates row too, whose gate round is exempt, so only its flip and push are budgeted.
  - **Deviations from plan:** The boundary-check addition is a new **Changed 2026-12-09 (`feat_run_gates_round_driver`).** paragraph directly after that **Not yet run.** paragraph, not a sentence inside it, so the diff of `docs/flow-graph-walker.md` keeps only additions plus the one replaced C2 sentence, as **Verification:** requires.
- [ ] **`docs/watcher.md`.**
  - In **When a launch takes it.**, the review-entry list gains `G` and its row.
  - The off-reason paragraph quotes the new reason exactly.
  - In **The sequence: …**, the driver's table becomes seven rows, ending with `task_run_gates` owning `G`, and the engine session starts at `D` after a passing gate round.
  - The shipped-scripts table's `launch-sandboxed-gates.sh` row names the `--stop <target> <label>` form and that only the run driver issues it, on a PAUSE.

**Verification:**

- `git grep -n -e "task_run_gates" -e "feat_run_gates_round_driver" -- docs/flow-graph-walker.md docs/watcher.md` lists each place above.
- `git grep -n "No drive has walked this row on the driver yet" -- docs/flow-graph-walker.md` prints nothing.
- Every dated paragraph that stood before this task is still present, byte for byte. Diff the file and find only additions, plus the one replaced sentence in the C2 **Not yet run.** paragraph.

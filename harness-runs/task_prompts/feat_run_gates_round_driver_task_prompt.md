`feat_run_gates_round_driver` moves Phase G's Run gates rounds (G.0, G.1, G.5) onto the run driver: the driver starts the round's type check and test suite, waits for the verdict, and on `pass` ticks `G` and goes on to Phase D. On `fail` it hands off at `G` to the engine session, which writes and applies the test fix plan as today. This is the item **Run gates rounds on the driver** in the run-phases plan (the issue *graphscene: every run phase on graphs, in build order*), the first of the two items Phase G, Run gates was split into. The second half, **Test fix plans on the driver**, moves G.2–G.4 next. After the skeptic review row, Phase G is the next phase the engine session still runs, and every driver walk today hands off there.

**Copy into each issue** (from the run-phases plan):
- **What the phase keeps from the orchestrator:** the STOP / `AUTONOMOUS_STOP` checks, heartbeat lines, the `<escalate>` park, the PAUSE protocol and self-pause on overload (`autonomous_pause_and_ledger.md` §2), its ledger flip, and the clean-tree commit points (`plan_orchestration_instructions_autonomous.md` → `## Autonomous-fork commit points`).
- **What a new graph or engine row lands with:** `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`. A new engine row changes the graph hash, so after its merge and re-render every paused or in-flight run parks once on the graph-change question. A row whose entries should launch the driver also extends the watcher's `PLANNING_DRIVER_REVIEW_ENTRIES` mirror and the test that holds it to the flow host's entries (`cli/test/watcher-planning-driver.test.mjs`).

## Decided

- **A pause during a gate round stops the worker's process group** (decided 2026-12-01).
- **A gate round is exempt from the boundary time check** (decided 2026-12-06): a round's length cannot be estimated (10, then 20, then over 40 minutes here; seconds in another adopter), so a function node may be marked exempt, and the gate round is. The check then budgets only the nodes after it. A job that runs out of time mid-round is caught by the hosted self-pause backstop, or by the job's end as a kill. Whether the mark is a property of the node or of its registration is this branch's call. Revisit once a measured estimate exists.
- **The gate round gets its own term**, apart from review `round` / `gate` (decided 2026-12-01).
- **Split from Phase G** (decided 2026-12-09): G.2–G.4 are **Test fix plans on the driver**. On `fail` this branch hands off at `G`; G.0 derives the round from the tree, so the engine session resumes at G.2 for that round without re-running the gates.
- **Gates never run unsandboxed** (standing rule): code the session wrote runs only inside a sandbox.
- **The real-run record is this branch's work** (2026-12-09): under `docs/flow-graph-walker.md` → `### Phase C2 — the skeptic review row` → **Not yet run.**, record that the *Feat headless qa skip* run (`feat_headless_qa_skip`, PR #565) was the first driver walk of row C2: a clean `PASS` with no findings and no questions (evidence: its `[skeptic-drive] C2: the skeptic review passed with no findings; no index to walk` log line and the `C2g` / `C2m` / `C2f` ticks). Drop it from the *still unwalked* list. No figure.

## Leads

_Starting points from the research, not requirements. The planning session decides what holds._

- **Who runs the gates.** The driver is a plain process the watcher starts, outside Claude Code's sandbox (`autonomous-watcher.sh`, the comment opening *"Steps 1 and 2 of the pilot's sequence"*). `launch-sandboxed-gates.sh` answers `pending` (it started the round under its own `bwrap` sandbox) or `in-session` (no `bwrap`, as on macOS). The engine session then issues `run-test-suite.sh` itself, inside its sandboxed Bash call (`plan_orchestration_instructions_core.md` → `### G.1`). The driver has no such call. Find the route on `in-session` that keeps the gates sandboxed: for example a node session whose only job is to issue the run form, an OS sandbox the driver applies itself, or a hand-off to the engine session. The main checkout's copy of the launcher is the one excluded command, and the target's own scripts are never run unsandboxed.
- **The wait.** The engine session loops on `run-test-suite.sh --wait <label>` with a STOP / PAUSE check on every call, and no `sleep` or `Monitor` (`### G.1`, step 3). On the driver, the loop is host code. Check what the staleness watchdog needs to see during a 40-minute wait (`check_stalled_runs`, `STALL_KILL_SECS`).
- **Pause and the process group.** The core says a gate run in flight is never stopped. The 2026-12-01 decision changes that for a pause. Check how `run-test-suite.sh` detaches the worker (its header comment, the INT handling near line 189) and what a resumed G.0 sees for a stopped round: `--wait` with no run in flight is today the no-verdict-line `<escalate>`.
- **Round derivation.** G.0 reads `test_fix_plans/<branch>_<gate_key>_round_<j>.md` and whether each is tracked. Its pending-answer arm needs `<park_answer_lookup>`. Decide what this branch's driver does when G.0 points at G.2 or G.4 (a hand-off at `G`, since those are the next branch's).
- **Time check.** `host/time_budget.py` (`CALL_SECONDS` = 60) and GraphScene's run loop (`graphscene/src/graphscene/engine/run_loop.py`). If the exemption is a node property, it may be a GraphScene feature (generic, provider-neutral).
- **Ledger and watcher.** `G` joins the driver's entries: `PHASE_TABLES` in `host/phases.py` and the watcher's `PLANNING_DRIVER_REVIEW_ENTRIES` (`A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f` today), with `PLANNING_DRIVER_OFF_REASON`'s wording. `G`'s flip condition is in the ledger template (*"the Run gates wrapper printed pass…"*).
- **Still unwalked on the driver** (record by hand if this run shows them, never as a unit's evidence): a driver-raised review park, a skeptic `PASS` with questions, A2's `FAIL` path, A1.5 with `phases.parity` on, a GitHub job's budget stop, a unit killed mid-run.

## Not this branch's work

- **Test fix plans on the driver**: G.2 `test-fix-plan-writer` and its architecture gate, the `fixable: 0` park and answer mode, G.3, the G.4 fix loop.
- **Run gates (`RG`)** for the user-review engine: it reuses this row with its own `<gate_key>`.
- **QA graph**: E.0–E.4 for terminal walkers.
- **No orchestrator session left**: the held-push park and the hand-offs across every phase.



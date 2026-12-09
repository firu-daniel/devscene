### Task 13 — Drive the Run gates row end to end along every route

**Goal:** One suite that drives the shipped `task_run_gates` graph through `run_gates_row` along every route the phase settled, over a planted repository. Each route's ledger, park file, pause record, narration and launcher calls are asserted as literals. The other suites test the parts; this one shows them composed.

**Depends on:**
- **Task 12**: `host/run_gates_run.py` → `run_gates_row(RunGatesRequest) -> RunGatesOutcome(kind, consumed, next_entry)`. `next_entry` is `"G"` on a hand-off with `G` open and `None` after the tick.
- **Task 9**: narration `[G · gates · round <j>] → run-test-suite.sh` first, then `[G · gates · round <j>] <verdict line>`, a `pending` verdict line each 60 s of waiting, and a relaunch once after a `no run in flight` read.
- **Task 7**: G.0's arms. `answer` and `fix` hand off with narrations `G: round <j> is pending an answer; the engine session resumes at G.2` and `G: round <j>'s test fix plan is in flight; the engine session resumes at G.4`.
- **Task 1**: the launcher's `--stop <target> <label>`, issued on a PAUSE.

**Where this layer stops.** This suite drives the row runner directly. Driving it through `run_engine` and the `devscene-run-driver` command is **Task 14**'s, once the row is in `PHASE_TABLES`. It changes no source module.

### Targets

- `devscene-flow-host/tests/test_run_gates_drive.py` (new)

**Work:**

- [ ] **The fake launcher.** Plant it with Task 9's `tests/fake_launcher.py` → `plant_launcher(main_repo, worktree, state_dir, branch, script)`, which returns the argv record file. Its steps: `pending` (writes `.running`, then `.verdict` after N polls), `pending_dead`, `in_session`, `refuse(<reason>)`, `stopped`, `none`. It writes the lane files as the real worker does. This suite adds no planter of its own and edits no support module.
- [ ] **The routes**, each a case whose header comment names the core sentence it shows (`plugin/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round`, `### G.1 Run the gates`):
  1. No index, `pass` → `G` `[x]` in the committed ledger; the flip commit then the push; `next_entry` `None`.
  2. No index, `fail <log>` → `next_entry` `"G"`, `G` still `[ ]`, no commit.
  3. `in-session` → `next_entry` `"G"`, the launcher called once, never `--stop`.
  4. A tracked round-1 index with `[ ]` → hand-off with the G.4 narration, the launcher never called.
  5. An answered `fixable: 0` round-1 index → hand-off with the G.2 narration, the launcher never called, and the pair not in `consumed`.
  6. A tracked all-`[x]` round 1 → the launch label `task_round_2`.
  7. A refusal → `park`; a second drive with the park unanswered → `park` with nothing launched; answered → the launcher re-issued and the pair in `consumed`.
  8. PAUSE planted after the first poll → `pause`, `--stop <worktree> task_round_1` recorded, the pause record naming phase `G`. A resumed drive with PAUSE gone launches again and ticks on `pass`.
  9. STOP mid-wait → `stop`, no `--stop` recorded.
  10. A `pending` whose worker never writes `.running` → one relaunch, then `park` quoting `no run in flight for task_round_1`.
- [ ] **The suite's frame.** Its header states its rule and its *"Deliberately not covered"* list: a real `bwrap` round, the watcher's stall watchdog and a GitHub job's budget stop, each left to a real run and recorded by hand. Set `PD_GATE_POLL_SECS=0` and drive with `asyncio.run(…)`. Assert no duration, and write every expected line as a literal.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_drive.py` passes, every route above a case of its own.
- The story index's first `Top risks:` entry is a pending answer misread as complete. Route 5 shows the drive hands off without launching.

**Deviations from plan:**
- **Assumption:** Route 8 and 9 plant PAUSE / STOP from the narrator when the gates heartbeat is narrated, as `tests/test_run_gates_run.py` does, so each lands at the wait's **first** poll rather than after it. The fake launcher cannot see the driver's polls, and `gate_round.py` narrates nothing per poll, so no planter hook can follow a poll deterministically. Reversible: a later per-poll hook would move the plant one poll later without changing an asserted line.
- **Assumption:** "the committed ledger" in route 1 is read with `git show HEAD:<ledger>` after a commit-wrapper stub that really runs `git add` / `git commit` on the ledger and prints a fixed `commit_sha:`; the flip-then-push order is read from one `calls.log` both stubs append to. The real `commit-on-branch.sh` is not run: it is `cli/`'s, outside this layer. Reversible.

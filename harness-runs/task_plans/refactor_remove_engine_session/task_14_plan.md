### Task 14 — Describe a headless run without an engine session in the operating documents

**Goal:** the documents a person operates the harness from describe one way for a headless run to go: the watcher starts the run driver, and the driver starts every agent session.

**Depends on:** Tasks 2 to 4, which changed the shipped scripts, and Task 7, which changed the plugin's Run gates text:

- The watcher starts no agent session. It passes the driver, after `--`, the agent CLI and the shared session flags, which `spawn_engine`'s `session_flags` alone builds; the driver adds the rest.
- The driver's only accepted hand-off is `consumed:` then `next: done`. Status `0` with anything else is a failed drive on every engine: no session starts, the run is `failed`, and `watcher.log` has one line opening `planning driver failed for '<branch>' (devscene-run-driver exit 0)`, which quotes a ledger entry when the driver named one. In a job it is relaunched as any failed drive is.
- A resume passes no text to a session. `pause_note_stale` only tells the next job whether a carried pause note is this run's.
- A round no longer needs the user-review command file to be ready.
- Task 7 removed the binding `<gate_launcher>` from the implementation cores, the mode contract and the four forks. `### G.1 Run the gates`, step 2, of `plugin/instructions/plan_orchestration_instructions_core.md` now issues the run form, `run-test-suite.sh`, directly. The run driver alone issues `launch-sandboxed-gates.sh`, from `devscene-flow-host/src/devscene_flow_host/host/gate_round.py`.

### Targets

- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/cli.md`

**Work:**

- [ ] `docs/watcher.md` §1: the drop selects an engine, `task`, `user_review` or `docs`, not a command. The table's column takes those names, so no bare slash command is left in it. Steps 6 and 7 speak of the driver's exit and of the sessions it starts.
- [ ] `docs/watcher.md` §2 → `### Script-driven planning`: the three sequences and the exit table lose the engine session and the accepted ledger entry, and gain the failed drive. Cite the test as *"a hand-off of next: done archives the consumed pair, and the watcher starts no session"*. State what a node session gets from the shared flags, whose producer is no longer `session_exec`. Correct what a round needs to be ready, and the script table's callers of `run-summary.sh` and `launch-sandboxed-gates.sh`.
- [ ] `docs/watcher.md`, run analytics and §4: an engine session is a recorded session the watcher started itself, before 2026-12-25; its figures stay. The background-wait ceiling now reaches the driver and every session it starts; the measured incident keeps its text. A resume starts the driver again, which reads the ledger, the checklist and the answered pairs itself.
- [ ] `docs/remote-execution.md`: drop the engine session, the clause that told a resumed session there was no pause note, and the clause that told a session to skip the interactive tests. The driver gets `--remote-skipped qa` and records the skip on the ledger. What the run records stays as it is.
- [ ] `docs/cli.md`: `run-summary.sh` is called by the run driver or by the session of a flow typed in a terminal; a push that is refused is one an agent or the driver makes; the measurement it points to in `docs/development.md` §6 is of a launch prompt the watcher no longer sends. Two passages lose the removed binding. **What a host needs.**: a semi-autonomous flow and an autonomous flow typed in a terminal run the gates through the run form that G.1 step 2 issues; drop the binding, the manual entry point and the citation of the forks' binding tables. **Four scripts run outside the sandbox, each in one spelling.**: the run driver issues the launcher, in the literal spelling given there; cite `gate_round.py` in place of G.1 step 2 and the binding.

**Verification:**

- `git grep -nE 'engine session|launch_prompt|session_exec|launch prompt' -- docs/watcher.md docs/remote-execution.md docs/cli.md` finds only the analytics definition, the dated incident and the pointer to the measurement.
- `git grep -n 'gate_launcher' -- docs/watcher.md docs/remote-execution.md docs/cli.md` has no hits, and no sentence of the three says that an agent session issues `launch-sandboxed-gates.sh`.
- Re-run the story index's derivation entry A: every file it lists has a row in the register.
- Each log line, field and function the three documents name exists in `cli/templates/scripts/autonomous-watcher.sh`.
- Where a sentence means the session of a flow typed in a terminal, it says so.

**Deviations from plan:**

- The three documents already said "a flow started from a terminal", so the new sentences use that phrase instead of "typed in a terminal".
- Sentences beside the listed ones described the watcher's own session too, and were corrected with them: who writes `<branch>.stream.jsonl` and when, what the keep-awake hold follows, which subshell removes the environment names, who runs the stream formatter, and the callers of `commit-on-branch.sh`, `flow-walker.sh`, `run-test-suite.sh` and `prompt-injection-screen.sh`.
- Until Task 15 lands, `scripts/check-command-spelling.sh` (gate 6d) reports its three `docs/watcher.md` exemptions as stale, because the table's slash commands are gone. Task 15 drops them.

### Task 3 — State Phase G's driver path in the core, the fork's `G` bullet and `AUTONOMOUS_FLOW.md`

**Goal:** Write down, in the plugin documents an engine session reads, what the run driver now does with Phase G under `execution.scriptDrivenPlanning`. Also state where the engine session picks up after it, so a session handed off at `G` or `D` knows what already ran.

**What the driver does — the facts this task states; later tasks implement them.**
- Under script-driven planning, `devscene-run-driver` walks `<scripts_dir>/flows/task_run_gates.graph.json` once every ledger entry before `G` is resolved.
- It derives `<gate_round>` exactly as `### G.0 Resolve the round` does. Only on the arms that run G.1 does it start the round. It issues the main checkout's `launch-sandboxed-gates.sh <repo_root> <gate_key>_round_<gate_round>` itself, as a plain process outside any session's sandbox, and never runs the run form or `--wait` of the run copy's own `run-test-suite.sh`.
- It reads the round's verdict from the wrapper's lane files, with STOP, the kill switch and PAUSE checked on every poll.
- On `pass` it ticks `G` alone with the ledger-flip commit and pushes, so the engine session enters at Phase D.
- It hands the engine session off at `G` on `fail`, on the launcher answering `in-session`, and on a G.0 arm that resumes at G.2 or G.4. The session then runs Phase G as written. On `fail` its G.1 collects the same round's verdict, and the launcher reuses a finished one.
- A PAUSE during the wait stops the round's process group through the launcher's `--stop` form. STOP and the kill switch end the wait and leave the round running.
- A launcher refusal, or a lane with no run in flight after one relaunch, parks with the driver's own function-failure park, raised by the driver.
- The driver narrates G.1's step-1 and step-4 lines byte for byte.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] **The core's `## Phase G — Run gates`.**
  - Add one driver paragraph after the phase's opening paragraphs and before `### G.0 Resolve the round`, stating the facts above in the form of the Phase C2 driver paragraph (`## Phase C2 — Adversarial skeptic review of the implemented branch` → *"On the opt-in script-driven planning path no session runs this phase: …"*). Close it with *"Off that path, this phase runs as written above."*
  - Put no fenced block in it. Leave G.1 step 1's and step 4's heartbeat text untouched: Task 11 holds the driver's literals to them.
- [ ] **The core's `### G.1` → *"A gate run in flight is never stopped or re-launched …"* bullet.** Add one sentence naming the one exception: the run driver's wait stops the round's process group on a PAUSE, `## Phase G — Run gates` → its driver paragraph. The bullet still binds every session.
- [ ] **The core's Phase C2 driver paragraph.** It closes with *"The engine session therefore enters at Phase E with `C2f` resolved."* Replace that sentence with one saying the engine session enters at the ledger's next open entry after `C2f`, and that where that entry is `G`, `## Phase G — Run gates` → its driver paragraph runs first.
- [ ] **The autonomous fork's `## Override G` → the `G` bullet.** Add *"On the opt-in script-driven path the run driver flips `G` alone, then pushes, after its own wait reads `pass` (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates`)."*. Keep the bullet's existing sentences.
- [ ] **`plugin/docs/AUTONOMOUS_FLOW.md`.**
  - **Deviations from plan:** The routing row's closing citation list also gained `## Phase G — Run gates`, so the row cites the core section its new clause describes, as it does for every other driven phase. The Run gates row's new clause carries the same core citation.
  - In the planning-loop routing row's driver sentence, add *"then walks `flows/task_run_gates.graph.json` — G.0's round and one gate round through the main checkout's launcher, ticking `G` on `pass`"* after the skeptic graph's clause. Its closing hand-off clause stays.
  - In the **Run gates phase** row, add that on the script-driven path the run driver issues the launcher and waits on the lane itself, handing off on `fail` or `in-session`.

**Verification:**

- `git grep -n -e "task_run_gates" -- plugin` lists the core's driver paragraph and both `AUTONOMOUS_FLOW.md` rows, and no other file.
- The core's `## Phase G — Run gates` and `### G.1 Run the gates` sections still carry exactly the fenced blocks they carried before, so `read_prompt_blocks` and every reader of those headings are unaffected. Compare `grep -c '^```'` over the section before and after.
- Check by reading that the new text uses only `${CLAUDE_PLUGIN_ROOT}`-rooted citations and `<…>` placeholders, with no adopter literal such as `harness-runs` or `scripts/`.

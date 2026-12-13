### Task 2 — State the driver's fix loop and round-cap park in the Phase G prose

**Goal:** Make the plugin's description of the run driver's Phase G true after this branch: the driver runs G.4 and G.5 itself and raises the round-cap park, and hands the engine session off at `G` only on `in-session`.

**Where this task stops.** Only the sentences about the **driver** change. The steps an engine session follows — G.0 to G.5, their prompts, heartbeats and fenced blocks — stay byte for byte, because an orchestrated run still executes them and the flow host cuts its prompts from them. Nothing about the user-review engine's Phase G changes.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` — the one paragraph under `## Phase G — Run gates` opening "On the opt-in script-driven planning path the run driver".
- `plugin/docs/AUTONOMOUS_FLOW.md` — the two table rows opening "Routing of the planning loop" and "Run gates phase — the Run gates wrapper".

**Work:**

- [ ] **Core paragraph, the loop.** After the sentence "After G.3 it re-derives the round as G.0 does.", state: on G.0's tracked-with-a-`[ ]`-entry arm it runs G.4 itself, the unit loop's row `G.4` with no per-unit review, one commit and one push per finding, the `already_passing` close included; when no finding is open it re-derives the round and runs the next round's gates, as G.5 does. State that an answered park of a finding reaches that finding's next implementer, and is consumed once that finding's commit lands.
- [ ] **Core paragraph, the cap and the hand-off.** Replace the sentence opening "It hands the engine session off at `G` only on" with: on a `fail` at `MAX_GATE_ROUNDS` or later it raises G.1's round-cap park itself, and writes no plan; it hands the engine session off at `G` only on the launcher answering `in-session`, and that session runs this phase as written. Keep the rest of the paragraph.
- [ ] **`AUTONOMOUS_FLOW.md`, routing row.** Replace "G.0's round and one gate round through the main checkout's launcher, ticking `G` on `pass`" with a clause naming the gate rounds through the launcher, each failed round's test fix plan and its fix loop over row `G.4`, ticking `G` on `pass`.
- [ ] **`AUTONOMOUS_FLOW.md`, Run gates row.** Replace "writes, gates and commits the round's test fix plan, and hands the engine session off at `G` on an open plan, `in-session` or the round cap" so that it also says the driver fixes the plan's findings and raises the round-cap park, and hands off at `G` only on `in-session`.

State each behaviour once and cite the G-section that owns it; do not re-walk G.1's round-cap bullet or G.4's row (`harness-runs/lessons.md` → *Agent prose*).

**Verification:**

- `git diff` on the core touches exactly one paragraph, and no heading, fenced block, heartbeat or bullet under `### G.0` to `### G.5`.
- `git grep -nE "open plan, .in-session|G\.0's round and one gate round" -- plugin` prints nothing.
- The new core text names no path under the clarifications directory: `cli/test/run-gates-park-answer.test.mjs` case (d) forbids it.

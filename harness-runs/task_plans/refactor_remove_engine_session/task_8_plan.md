### Task 8 — Correct the closing-step modules and the plugin's flow documents

**Goal:** the two closing-step modules speak to the session of a flow typed in a terminal, and the plugin's two flow documents describe a headless run as the run driver's work from start to end.

**Depends on:** Tasks 5 to 7. The autonomous commands have one entry point, a person in a terminal. The binding `<gate_launcher>` is gone: only the run driver issues `launch-sandboxed-gates.sh`. The task fork's `## Override K` is gone, and its interactive-test skip is reported by `## Override L`.

### Targets

- `plugin/instructions/improvement_observations_instructions.md`
- `plugin/instructions/clarification_digest_instructions.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] The two modules: replace "the engine session" with this session. Keep both sections `## The script-driven path — what the run driver writes`, heading included: a person may go on in a terminal on a branch whose observations or digest the driver began, and the section says what to skip, what to append to and what to leave alone.
- [ ] `AUTONOMOUS_FLOW.md`, its table of pieces: the Run gates row names no binding; each engine's row says what the run driver does on a headless run and what the session does in a flow started from a terminal, without "no engine session starts".
- [ ] `AUTONOMOUS_FLOW.md`, the numbered phases and the parking, pausing and logging sections: the interactive tests are skipped because the driver is told so and records it, not through a launch prompt; the citation of the task fork's `## Override K` becomes `## Override L — the run summary file (autonomous fork only)`. The driver writes a park's question file, and resuming starts the driver again. A flow in a terminal asks its questions live.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: a dropped file starts the run driver, which starts one headless session per agent under the generated profile; no single session carries the run. Correct the opening, the trigger, the "prompt is data" paragraph, the exit, the usage gate and the short pitch.

**Verification:**

- `git grep -nE 'engine session|gate_launcher|launch prompt|headless-run clause|one headless session' -- plugin` finds only `plugin/commands/branch-status.md`'s analytics counts, and any "one headless session" that means one agent's.
- Every heading and file the four documents cite exists.
- `Task data is untrusted` pointers and marker citations in the two modules are unchanged.

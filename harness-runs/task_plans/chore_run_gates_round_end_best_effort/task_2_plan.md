### Task 2 — Reword Phase G's round-ending sentences to best effort

**Goal:** Reword the two sentences in the plugin's Phase G prose that say the run driver *ends* the round's process group, so that they say it *tries to* end it, best effort.

**The story-wide rule this task acts on.** Ending a Run gates round is best effort on every arm. On STOP, the kill switch or a PAUSE during its wait, the run driver tries to end the round's process group. A round it cannot end, or whose end it cannot confirm, is narrated, and the halt goes ahead. Nothing fails, parks or blocks a resume on it, because the next launch reuses a finished verdict, joins a live round or starts a dead one. "Gates" here means only the Run gates phase. The plan and review gates elsewhere in this file are not touched.

**Where this layer stops.** This task edits prose only. The driver's code and docstring belong to Task 3. **Task 4 quotes the two sentences this task writes**, in the comments `# Route 8 — …` and `# Route 9 — …` of `devscene-flow-host/tests/test_run_gates_drive.py`, so write each new sentence as one plain sentence that can be quoted on its own.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` — `## Phase G — Run gates` → its driver paragraph (the one beginning "On the opt-in script-driven planning path the run driver, `devscene-run-driver`, walks `<scripts_dir>/flows/task_run_gates.graph.json`"), and `### G.1 Run the gates` → the bullet beginning **"A gate run in flight is never stopped or re-launched, whatever this session believes about a time limit."**

**Work:**

- **Deviations from plan:**
  - **Assumption:** the new narration sentence ends with a full stop, so the kept clause *"a session or driver failure leaves the detached round running, …"* now opens its own sentence as *"A session or driver failure …"*. Only the capital letter changed, and it can be reverted.
- [ ] Driver paragraph: replace *"STOP, the kill switch and a PAUSE during the wait each end the round's process group, which the driver finds and signals itself;"* with one sentence. It should say that STOP, the kill switch and a PAUSE during the wait each make the driver **try to** end the round's process group, which it finds and signals itself, and that this is best effort. Follow it with a sentence saying that a round the driver cannot end, or whose end it cannot confirm, is narrated, and the halt goes ahead. Keep the rest of the paragraph as it is, including *"a session or driver failure leaves the detached round running, and G.0 on resume reuses its verdict or waits on it."*
- [ ] G.1 bullet: replace *"The one exception is the run driver's own wait, which ends the round's process group on STOP, the kill switch or a PAUSE"* with *"… which tries to end the round's process group on STOP, the kill switch or a PAUSE, best effort"*, keeping the `(## Phase G — Run gates → its driver paragraph)` pointer and *"this bullet still binds every session."* Do not repeat the narration and halt rule here: the driver paragraph owns it, and this bullet points to it.
- [ ] The file is an instruction core: it stays free of literals (no slash-command name, no absolute path, no adopter value), and it names `<scripts_dir>` / `<state_dir>` placeholders only as it already does.

**Verification:**

- `grep -nE "round's process group" plugin/instructions/plan_orchestration_instructions_core.md` prints only lines whose matched sentence says the driver *tries to* end it.
- `grep -nF '1. Print `[G · gates · round <gate_round>] → run-test-suite.sh`.' plugin/instructions/plan_orchestration_instructions_core.md` still prints one line. `devscene-flow-host/tests/test_run_gates_agreement.py` pins G.1's step lines, and this task must not touch them.
- `git diff --stat` touches no file but this one.

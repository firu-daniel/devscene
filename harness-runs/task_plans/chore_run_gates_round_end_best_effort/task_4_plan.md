### Task 4 — Reword the flow host's README and run-gates suites' round-ending prose

**Goal:** Reword the flow host's README bullet and the run-gates suites' docstrings and route comments, so that STOP, the kill switch and PAUSE *try to* end the round, best effort, and so that the two route comments quote the plugin's reworded Phase G sentences exactly.

**Depends on:** Task 2, which rewrites two sentences in `plugin/instructions/plan_orchestration_instructions_core.md`: the driver paragraph of `## Phase G — Run gates`, so that STOP, the kill switch and a PAUSE make the driver *try to* end the round's process group, and the `### G.1 Run the gates` bullet's *"The one exception is the run driver's own wait, which tries to end the round's process group …"*. This task copies those sentences from the file as Task 2 left them, never from this plan. Task 3 leaves the narration literals byte for byte, including `"G: <trigger> during <label>: no round in flight to end"`, which these suites assert. This task changes **no assertion and no test logic**.

**The story-wide rule this task acts on.** Ending a Run gates round is best effort on every arm. The driver tries to end the round's process group. A round it cannot end, or whose end it cannot confirm, is narrated, and the halt goes ahead. Nothing fails, parks or blocks a resume on it.

### Targets

- `devscene-flow-host/README.md` — the `host` bullet's `host/gate_round.py` → `run_gate_round` clause.
- `devscene-flow-host/tests/test_run_gates_drive.py` — the module docstring and the `# Route 8 — …` and `# Route 9 — …` comments.
- `devscene-flow-host/tests/test_run_gates_run.py` — the module docstring.

**Work:**

- [ ] `README.md` → `host` bullet: change *"ends the round's process group itself on STOP, the kill switch or PAUSE (`_end_round`)"* to *"tries to end the round's process group itself on STOP, the kill switch or PAUSE, best effort (`_end_round`)"*. Change nothing else in the bullet.
- [ ] `test_run_gates_drive.py` → module docstring: change *"PAUSE ends the round"* and *"STOP ends the round"* to say that each **tries to** end the round. Above `test_pause_ends_the_round_and_a_resumed_drive_launches_it_again` and `test_stop_mid_wait_ends_the_round_and_halts`, change the `# Route 8 — G.1 "…"` and `# Route 9 — Phase G's driver paragraph "…"` comments so that the quoted text is the sentence as Task 2 left it, byte for byte. Do not rename the two test functions: their names are not prose a reader takes as a promise, and they assert only `no round in flight to end`.
- [ ] `test_run_gates_run.py` → module docstring: change *"PAUSE mid-wait ends the round"* and *"STOP and the kill switch mid-wait end the round and halt"* to *try to end*.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_drive.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_run.py` pass unchanged in count.
- Each quoted string in the two route comments is found verbatim in `plugin/instructions/plan_orchestration_instructions_core.md` by `grep -cF '<the quoted text>'`, with a non-zero count for each.
- `bash scripts/python-service.sh --package devscene-flow-host lint` passes. Lines stay within 100 characters.
- `git diff -U0 -- devscene-flow-host/tests` shows changed lines only inside docstrings and `#` comments.

### Task 4 — Run a gate round unsandboxed when the launcher answers `in-session`

**Goal:** `run_gate_round` carries a round to its verdict whichever way it was started: under the launcher's sandbox, or, only on the launcher's `in-session` answer, by starting the run copy's `run-test-suite.sh` itself.

**Depends on:** Task 1, which removed the outcome `in_session` from both Run gates graphs.

**The security rule this task holds.** The only thing that leads to an unsandboxed round is the main checkout's launcher answering `in-session` with exit `4`. The launcher gives that answer only when `<main checkout>/.claude/settings.autonomous.json` has `.sandbox.enabled` `false`. Never read a profile, an environment variable, the run copy's configuration or an earlier answer to decide it, and ask the launcher again on every start, the relaunch included. Exit `2` still raises `GateRoundError` and runs nothing.

**The conventions rule this task departs from.** `.claude/context/devscene-flow-host.md` → `## Errors` says of a function in a flow's function table, which `run_gate_round` is: *"Its commit wrapper, scripts and trusted paths come from the main checkout, never the run copy"*. This task makes one decided exception to it:

- **Bound.** The exception is `run-test-suite.sh` alone, and only after the main checkout's launcher answered `in-session` for that start. The launcher, the scripts directory's name and every other script still come from the main checkout.
- **Licence.** The task prompt's decision of 2026-12-19: with the sandbox off, *"the driver runs the gates itself, unsandboxed"*.
- **Why not the main checkout's copy.** `run-test-suite.sh` takes its root from its own location (`root="$(hr_script_root "$script_dir")"`), so the main checkout's copy would gate the main checkout's tree, not the run's.

**What `run-test-suite.sh` does** (`cli/templates/scripts/run-test-suite.sh`, unchanged): `bash <path> <label>` detaches a worker and prints `pending` with exit `3`; for a finished verdict it can reuse it prints `pass` with exit `0` or `fail <log path>` with exit `1`; it refuses with exit `2`, nothing on stdout and one `run-test-suite.sh: <reason>` line on stderr. For a label already running it blocks for up to a minute. The worker's process `args` are `bash <scripts dir>/run-test-suite.sh <label>`; it has no process group of its own unless its starter gives it one. The worker's lane files are the ones `read_gate_lane` reads.

**What this task does not do.** What each row does when its walk ends is Task 5's. `RunGatesOutcome.next_entry` and `RowOutcome.next_entry` stay for now.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gate_round.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_gates.py`
- `devscene-flow-host/tests/fake_launcher.py`
- `devscene-flow-host/tests/test_gate_round.py`
- `devscene-flow-host/tests/test_run_gates.py`
- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_review_gates_agreement.py`

**Work:**

- [ ] `gate_round.py`, starting: `GateRoundKind` becomes `pass`, `fail`, `interrupted`; `IN_SESSION_LINE` goes. On `in-session`, narrate a new `UNSANDBOXED_LINE` naming the label and that the main checkout's profile has the sandbox off. Then read the lane: a live round (`pending`) is joined and nothing is started, so STOP is seen at once; any other lane answer, a `RecordError` included, starts the suite, which decides itself whether a finished verdict still counts. Start `bash <worktree>/<main checkout's scriptsDir>/run-test-suite.sh <label>` as one argument vector with no shell, in the worktree, with the request's `environ` less `RUN_TEST_SUITE_WORKER`, and with `start_new_session=True` so its worker is in a process group of its own. Exit `3` with `pending`, `0` with `pass` and `1` with a `fail ` line all go on to the existing wait on the lane. Exit `2` is a `GateRoundError` with the script's stderr line; anything else is one naming the exit and stdout.
- [ ] `gate_round.py`, ending: on STOP, the kill switch or PAUSE, a round started by the launcher is ended exactly as today. For an unsandboxed one, find the process-table lines whose `args` are exactly the worker's (spelled with `os.path.abspath`, as the supervisor's are) and take their process group: a gate's subshell has the same `args`, so several lines in one group are one round. No line narrates `NO_ROUND_TO_END_LINE`. More than one group, or the driver's own group (`os.getpgrp()`), is narrated as not ended with its cause and signals nothing. Otherwise send `TERM` and wait as today; share that part rather than copying it. Rewrite the module docstring's rule, which still says a run-copy script is never run here: it states the one exception, its bound and why the main checkout's copy cannot serve, as given above.
- [ ] `run_gates.py`: remove `IN_SESSION_OUTCOME`, its `_ROUND_OUTCOMES` row and the docstring's mentions of it. The round cap needs no change: a `fail` at `MAX_GATE_ROUNDS` is `round_cap` however the round was started.
- [ ] `core_agreement.py`: check 22 `round-hand-off` keeps only `resolve`'s `fix` edge to `pick`; drop its `in_session` row and docstring clause, and the matching cases in `test_core_agreement.py` and `test_review_gates_agreement.py`.
- [ ] Tests. `fake_launcher.py` gains `plant_suite`, which plants a scripted `run-test-suite.sh` under the run copy's scripts directory, playing `pending`, `pending_dead`, `refuse` and a reused verdict through the same lane writers, and recording its argument vector and environment. `test_gate_round.py` covers, for an unsandboxed round: pass; fail; a live round joined with no second start; a reused verdict; a refusal's exact message; a missing script; one relaunch, which asks the launcher again; a second dead lane raising; STOP, the kill switch and PAUSE each ending the group; no worker; two groups; the driver's own group never signalled; and the launcher's exit `2` never starting the suite. One case runs the real `cli/templates/scripts/run-test-suite.sh` with its library, copied into a repository under `tmp_path`, to a verdict and shows its worker's group is not the test's own.

**Verification:**

- The four suites named above pass, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- `grep -rn 'in_session\|IN_SESSION' devscene-flow-host/src/devscene_flow_host/host/run_gates.py` prints nothing.
- The mirror case `test_the_supervisor_args_mirror_the_launcher` has a sibling that reads `run-test-suite.sh`'s detach line, so a change to the worker's `args` fails a test.

**Deviations from plan:**

- `tests/test_core_agreement.py` does not pass whole: four docs-survey cases fail, `test_the_real_docs_survey_graph_agrees_with_the_real_documents`, `test_a_docs_survey_tick_that_landed_wrong_routed_to_a_node_is_found`, `test_a_docs_document_heading_missing_from_the_instructions_is_found` and `test_the_real_round_docs_survey_graph_agrees_with_the_real_documents`. Each reports only the extra violation that node `switched_off` names `settle_docs_phase_off`, which the host's function table does not hold: Task 1 put it in the graphs and Task 9 adds it to the host. Every Run gates case in the file passes.
- **Assumption:** the scripted suite's `reused` step prints the verdict the test planted in the lane rather than writing one, as the real script does; reversible, since only the test support reads it.
- Ending a round follows how this call started it. A round the launcher left live, joined on a later `in-session` answer after the profile changed, is looked for by the unsandboxed worker's `args`, so it is narrated as `no round in flight to end` and keeps running.

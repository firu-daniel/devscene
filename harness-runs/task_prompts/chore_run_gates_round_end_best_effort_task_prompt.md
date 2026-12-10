Ending a **Run gates round** — the detached type check and test suite that Phase G starts through `launch-sandboxed-gates.sh` — becomes **best effort** everywhere: the harness tries to end the round on STOP, the kill switch and PAUSE, but nothing fails, parks or blocks a resume when it cannot end it, or cannot tell whether it did. The tests that cover ending a round hold to the same rule.

"Gates" here means only the **Run gates phase** (ledger entry `G`, the `task_run_gates` graph, `host/gate_round.py`, `launch-sandboxed-gates.sh`, `run-test-suite.sh`). It does not mean the plan and review gates on the flow graph (the business-parity, architecture and task-plan-reviewer gates of `P1` and `R1`, the meta-review gates and the like), which this issue does not touch.

## Why

Seen on `feat_macos_run_gates_sandbox`. To end what a macOS gate round leaves running, the skeptic review added a sweep: each round's worker got an environment marker, and the supervisor sent `TERM` to every process whose `ps -E` line carried it. Its two tests failed in every setting:

- Inside any Seatbelt sandbox, `/bin/ps` cannot run at all: it is setuid root, and Seatbelt refuses to execute a setuid binary in a sandboxed process, even under `(allow default)` (owner's hand probe, 2026-12-10).
- Outside the sandbox, `ps -E` runs, but macOS hides the environment of Apple-signed system binaries. A marked `/bin/sleep` or `/usr/bin/perl` does not show the marker; a marked Homebrew `node` does (hand probe, 2026-12-10, macOS 15). So the sweep missed nearly every real escape.

The sweep was reverted on that branch. The wider point: finding and killing processes depends on OS permissions that change between OS versions, between vendors and with whatever other protection an adopter runs, and DevScene cannot know or control which ones an adopter has. Ending a round exists so a halted run does not keep a 40–50 minute suite running for nothing, and so a paused run can resume cleanly. For most adopters' suites, which run for seconds, it matters little. It is worth trying; it is not worth failing over.

## Decided

- **Ending a Run gates round is best effort on every arm** (owner decision, 2026-12-10): the driver's STOP, kill-switch and PAUSE path, the Linux `bwrap` arm and the macOS Seatbelt arm alike. A round that could not be ended, or whose end could not be confirmed, is narrated and the halt goes ahead. The next launch already reuses a finished verdict, joins a live round or starts a dead one.
- **No test requires a confirmed kill.** A test may check that the harness *tried* (the right signal to the right target, the right narration line) and that nothing fails when the attempt does not land. It must not fail because a process outlived the round, or because the test could not read the process table.
- **No process detection by environment, and no new sweep.** The macOS gap stays a recorded residual (`docs/sandbox-record.md` residual 13, which already says so after `feat_macos_run_gates_sandbox`).
- **The Linux PID namespace stays.** `bwrap --unshare-all --die-with-parent` ends the namespace's processes through the kernel, with nothing detected or swept, so it is not the fragile kind. Only claims and tests that *depend on* that end are in scope.

## Leads

_Starting points, not requirements. The planning session decides what holds._

- **The driver already degrades.** `devscene-flow-host/src/devscene_flow_host/host/gate_round.py` → `_end_round` never raises: it narrates `ROUND_ENDED_LINE`, `NO_ROUND_TO_END_LINE` or `ROUND_NOT_ENDED_LINE` with the cause, and the halt goes ahead. It reads the process table with `ps -A -ww -o pid=,pgid=,args=` on the host and matches the supervisor's command line, not its environment. Possibly no code change there; its module docstring's "What ends the round" could say "best effort" in so many words.
- **Its tests may assert a confirmed end.** `devscene-flow-host/tests/test_gate_round.py` → the STOP, kill-switch and PAUSE tests assert `ended the round's process group` and then `os.killpg(pid, 0)` raising `ProcessLookupError`. They inject the process table, but they still start a real supervisor and require that its group is gone. Check whether that is a confirmed-kill requirement under the rule above, or a fair check of the driver's own signal on a process the test owns.
- **The launcher's tests.** `cli/test/launch-sandboxed-gates.test.mjs` has `alive()` and `groupAlive()` helpers. Check every test that waits for a process or group to end, on both arms, and whether it would fail on a host where that end cannot be seen.
- **The lessons ledger states the opposite.** `harness-runs/lessons.md` holds: *"Every signal that halts an unattended run until someone resumes it (STOP, the kill switch, PAUSE) ends the detached work the run started whenever the resume can restart or reuse it; only a session or driver failure leaves that work running."* (taught by `feat_run_gates_round_driver`). A reviewer grading against it would ask for a guaranteed end again. It probably needs rewording to "tries to end", with the best-effort rule, and its ledger edit is the owner's to make by hand.
- **Prose that promises an end.** Check `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates`, `plugin/docs/AUTONOMOUS_FLOW.md`, `docs/flow-graph-walker.md` (row G), `docs/cli.md` and the launcher's header (`START, SUPERVISE, WAIT`) for wording that says a halt *ends* the round's work rather than *tries to*.
- **Pause and resume during a round** is the case that motivated ending it at all. Check that a resume with the old round still running (not ended, or not confirmed ended) already works: the launcher's `ONE RUN PER LABEL` joins the live round or reuses its verdict.

## Out of scope

- The plan and review gates on the flow graph.
- Making Run gates faster.
- Removing the `bwrap` PID namespace or `--die-with-parent`.
- Any new mechanism for finding escaped processes, on any OS.

## Done when

- Every statement of what ending a Run gates round does — code comments, plugin instructions, docs, the launcher header — says it is best effort, and none promises that the round's processes end.
- No test fails because a process outlived a round or because the process table could not be read; each round-ending test checks the attempt and the narration.
- The lessons-ledger line above is reworded (by the owner), or the plan records why it already holds.


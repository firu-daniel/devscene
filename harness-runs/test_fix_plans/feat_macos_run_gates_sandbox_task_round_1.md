# Test Fix Plan: feat_macos_run_gates_sandbox — task round 1

## Context

- **Branch:** `feat_macos_run_gates_sandbox`
- **Log:** `harness-runs/test_run_logs/feat_macos_run_gates_sandbox/task_round_1.log`
- **Summary:** The typecheck gate passed, and the test gate failed only because run-gates gate 4 (`npm test`) failed two new Seatbelt tests, `(sb6)` and `(sb7)` in `cli/test/launch-sandboxed-gates.test.mjs`. Both fail because this round's suite ran inside the session's macOS sandbox, and that sandbox refuses to exec `ps`, so the supervisor's marker sweep reads no process table. Neither failure is fixable on the branch without a change this file may not plan.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop. `[ ]` markers anywhere else in this plan or its per-finding files are informational only.

None. No failure in this round is fixable on the branch; see `## Not fixable on this branch`.

## Must Fix

None.

## Not fixable on this branch

### (sb6) Seatbelt: a gate process that left the supervisor's group is ended when the round ends

**Quoted from the log:**

```
not ok 740 - (sb6) Seatbelt: a gate process that left the supervisor's group is ended when the round ends
  location: 'cli/test/launch-sandboxed-gates.test.mjs:1183:1'
  error: 'timed out waiting for the escaped process to end'
  stack: |-
    Object.until (file://cli/test/launch-sandboxed-gates.test.mjs:366:14)
    async TestContext.<anonymous> (file://cli/test/launch-sandboxed-gates.test.mjs:1191:3)
```

**Reason.** The test launches the Seatbelt arm with `STUB_GATE_ESCAPE: '1'`. The gate stub (`GATE_STUB`) then starts a `perl -MPOSIX -e 'POSIX::setsid(); …; sleep 600'` process that leaves the supervisor's group. The round itself works: the launch is `pending`, `collect` returns `pass` and the supervisor exits. Only the final `f.until(() => !alive(escaped), 'the escaped process to end')` times out. On a normal end, `lsg_round_sweep` in `cli/templates/scripts/launch-sandboxed-gates.sh` is the only thing that could end that process. It sends `kill -TERM 0` to its own group, which the escapee has left. It then reads `ps -E -ww -U "$UID" 2>/dev/null` and sends `TERM` to every line carrying `LSG_ROUND_MARKER=…`. When `ps` cannot run, the loop reads nothing and the escapee survives, with `2>/dev/null` hiding the refusal. That is the failure the log shows.

This round's `ps` could not run, for three reasons:

1. The main checkout's installed `scripts/launch-sandboxed-gates.sh` has no Seatbelt arm (it has no `seatbelt` line). On this macOS host its step 4 answers `in-session` (`not a bubblewrap host is \`in-session\``), so the round's suite ran inside the session's Bash sandbox, which is macOS Seatbelt.
2. `/bin/ps` is set-uid root (`-rwsr-xr-x  1 root  wheel … /bin/ps`).
3. The unit that added these tests recorded the refusal directly. In `harness-runs/skeptic_reviews/feat_macos_run_gates_sandbox_skeptic_review/finding_2.md` → `**Deviations from plan:**` → **Evidence downgrade, `(sb6)` and `(sb7)`.** it wrote: *"A probe … spawning `ps -E -ww -U <uid>` from Node … got `spawnSync ps EPERM`: this session's sandbox refuses to exec `ps`."* It saw the same two tests fail the same way, with `timed out waiting for the escaped process to end`, while the other 30 tests in the file passed. EPERM is `Operation not permitted`, the sandbox-refusal signature (`plugin/agents/layer-implementer.md` → **A sandbox refusal is the boundary working, in every mode.**).

In production, `devscene-flow-host/src/devscene_flow_host/host/gate_round.py` runs the launcher from the host, outside any session sandbox, and the user's hand-run probe (`answer_1.md`) saw the sweep find and end a `setsid()` escape. Nothing in this log shows a defect in the tree. The only branch-side ways to turn this test green are to skip or weaken `(sb6)` or to swap `ps` out of the sweep so the sandbox stops refusing. `## What you must not do` rules out both.

**Operator's remedy.** This plan cannot lift the refusal. Choose one of these:

- Run this round's Run gates outside the session sandbox, through the named opt-out: set `sandbox.optOut` with its `reason` in `devscene.config.json`, then run `init --upgrade`.
- Run `cli/test/launch-sandboxed-gates.test.mjs` by hand from a terminal outside any sandbox, and record the result against `docs/sandbox-verification.md` §11 `SG7`.
- Answer this park with an explicit sentence authorising a branch change that names this failure, for example a sweep that does not exec the set-uid `ps`. That moves the failure into the readiness list under an `**Authorised by:**` line.

### (sb7) Seatbelt: a TERM to the supervisor's group also ends a gate process that left it

**Quoted from the log:**

```
not ok 741 - (sb7) Seatbelt: a TERM to the supervisor's group also ends a gate process that left it
  location: 'cli/test/launch-sandboxed-gates.test.mjs:1194:1'
  error: 'timed out waiting for the escaped process to end'
  stack: |-
    Object.until (file://cli/test/launch-sandboxed-gates.test.mjs:366:14)
    async TestContext.<anonymous> (file://cli/test/launch-sandboxed-gates.test.mjs:1202:3)
```

**Reason.** The cause is the same as for `(sb6)`, this time on the `TERM` path. The test holds the gate (`STUB_GATE_HOLD`) and sends `process.kill(-supervisor, 'SIGTERM')`. It then waits until `!groupAlive(supervisor)`, and that wait passes, so the supervisor's group did end. It times out only at line 1202, waiting for the escapee. The supervisor's trap `trap 'lsg_round_sweep "$sb_marker"; rm -rf -- "$sb_tmpdir"; exit 143' TERM` runs the same `lsg_round_sweep`, and its `ps -E -ww -U "$UID"` read is refused in this round's session sandbox (`spawnSync ps EPERM`, recorded in the skeptic finding 2 deviation note quoted above), so the escapee gets no `TERM`. Turning this test green on the branch would mean skipping or weakening the test, or changing the code to get around the refusal. This plan may not do either.

**Operator's remedy.** The same as for `(sb6)` above.

## Source failures

- **Gate `typecheck` (`commands.typecheck`)** — exited 0; no failure.
- **Gate `test` (`commands.test`)** — exited 1, from `run-gates: 1 failed, 30 passed` → `4 npm test` (`FAIL  4 npm test (exit 1, 4173 s)`, `# fail 2`). The gate failure is these two tests and nothing else:
  - `not ok 740 - (sb6) Seatbelt: a gate process that left the supervisor's group is ended when the round ends` (`cli/test/launch-sandboxed-gates.test.mjs`) → `## Not fixable on this branch`, `(sb6)`. Class: new this round (no earlier-round log; first gate round).
  - `not ok 741 - (sb7) Seatbelt: a TERM to the supervisor's group also ends a gate process that left it` (`cli/test/launch-sandboxed-gates.test.mjs`) → `## Not fixable on this branch`, `(sb7)`. Class: new this round (no earlier-round log; first gate round).

The `SKIPPED` lines `13d` (container tests, not opted in) and `14d` (zizmor not available), and the list `gates this script cannot run`, are neither failures nor passes and yield no entry.

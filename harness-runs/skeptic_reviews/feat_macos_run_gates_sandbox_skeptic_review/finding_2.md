### 2. The Seatbelt supervisor ends nothing a gate leaves running or moves out of its group: add the per-round marker sweep the user chose

**Sites:**
- `cli/templates/scripts/launch-sandboxed-gates.sh` → the Seatbelt supervisor block, `if [ "$mode" = supervise ]; then` … `trap 'rm -rf -- "$sb_tmpdir"; exit 143' TERM` … `"$arm_bin" -p "$LSG_PROFILE" env "${LSG_ENV_ARGS[@]}" TMPDIR="$sb_tmpdir" \` (lines 725–745, a navigation hint).
- The same file → the helper block after `lsg_tmpdir_var()` (line 647, a navigation hint).
- The same file's header: THE SEATBELT PROFILE → *"The command: `sandbox-exec -p <profile> env -u <name>…"* (line 189), and START, SUPERVISE, WAIT → the `seatbelt:` item (lines 211–218).
- `cli/test/launch-sandboxed-gates.test.mjs` → `GATE_STUB`, test `(sb1) a Seatbelt run is pending, …` (its `argv` assertion), and after test `(sb5) …`.
- `docs/sandbox-record.md` → residual 13 → the **On macOS** sub-lists under **What that sandbox holds** and **What it does not hold**, the **What is owed.** bullet, and the paragraph carrying *"The macOS arm's rows are `docs/sandbox-verification.md` §11 `SG1`–`SG6`, all owed."*
- `docs/sandbox-verification.md` → `## 11. The macOS gate sandbox (owed)` (its table, after row `SG6`) and the **Since then.** paragraph (*"§11 holds the rows the gate launcher's macOS Seatbelt arm owes, SG1–SG6, all owed."*).
- `docs/cli.md` → *"the Seatbelt arm owed as [`sandbox-verification.md`](sandbox-verification.md) §11 `SG1`–`SG6`)"*.
- `docs/flow-graph-walker.md` → the **Changed 2026-12-10 (`feat_macos_run_gates_sandbox`).** paragraph, *"rows `SG1`–`SG6`"*.

**Class:** Wrong behaviour
**Failure:** On macOS, a gate process that calls `setsid()` or spawns detached keeps running with write access to the run copy after STOP, the kill switch or PAUSE, while the driver narrates `ended the round's process group`, and any process a gate leaves running outlives the round's normal end.

**Problem.** Finding 1 records the gap. This finding closes it, as the user decided (`harness-runs/clarifications/feat_macos_run_gates_sandbox/answer_1.md`, option (b) extended). The Seatbelt arm has no PID namespace. The supervisor's only cleanup is `rm -rf -- "$sb_tmpdir"`, both after `sandbox-exec` returns and in its `TERM` trap. `host/gate_round.py` → `_end_round` sends `TERM` to the supervisor's process group alone (`os.killpg(leader, signal.SIGTERM)`). It narrates `ROUND_ENDED_LINE` once `killpg(leader, 0)` raises `ProcessLookupError`, that is, once the supervisor exits. Both of these cases are reachable from session-written gate code:

1. A descendant that called `setsid()` is in no group anyone signals.
2. A descendant left running in the group gets no signal at all on a normal end, because the supervisor exits with `sandbox-exec`'s status and nothing follows.

Reachability was shown twice. This review's probe killed a leader's group while a `setsid()` child survived it (Finding 1 → **Proof**). The user's hand-run probe of 2026-12-10 (`answer_1.md`) showed three things: such an escape survives a group `TERM`; it stays under the Seatbelt profile, its writes to the blocked folder refused, including from new child processes; and a sweep of the processes carrying a per-round environment marker finds and ends it.

The supervisor does the sweep in both paths. `_end_round` needs no code change. Its `TERM` reaches the supervisor's trap once `sandbox-exec` returns, and the trap sweeps before the supervisor exits. The supervisor leads the group, so the group outlives the sweep, and `_end_round`'s narration stays true.

**What this review did not execute.** I could not run `ps -E -ww -U <uid>` in this session: the tool layer refused the command. The output shape the sweep parses rests on three things. The first is `ps(1)`'s documented BSD behaviour: the first column is the PID, `-E` appends the environment to the command column, and a header line opens the output. The second is the user's report that this exact form found the marked process. The third is `bash` 3.2's documented `trap ''`, `kill -TERM 0` and `<( … )` behaviour.

**Fix.**

- [ ] In `cli/templates/scripts/launch-sandboxed-gates.sh`, insert this helper directly after `lsg_tmpdir_var()`'s closing `}`, with one blank line on each side:
  ```bash
  # End what a Seatbelt round left running (START, SUPERVISE, WAIT, header):
  # ignore `TERM`, send it to this supervisor's own process group, then to
  # every process of this account whose `ps -E` line carries the word `$1`,
  # the round's marker assignment. A `ps` that fails sweeps nothing more.
  lsg_round_sweep() {
    local line pid
    trap '' TERM
    kill -TERM 0 2>/dev/null || :
    while IFS= read -r line; do
      line="${line#"${line%%[![:space:]]*}"}"
      pid="${line%%[[:space:]]*}"
      case "$pid" in '' | *[!0-9]*) continue ;; esac
      [ "$pid" != "$$" ] || continue
      case " ${line#"$pid"} " in
        *" $1 "*) kill -TERM "$pid" 2>/dev/null || : ;;
      esac
    done < <(ps -E -ww -U "$UID" 2>/dev/null)
  }
  ```
- [ ] In the Seatbelt supervisor block (`if [ "$mode" = supervise ]; then`, the second one), make these changes:
  - Directly after `sb_tmpdir="$LSG_TMPDIR"`, add `sb_marker="LSG_ROUND_MARKER=$$.$(date +%s).$RANDOM"`.
  - Replace the trap line with `trap 'lsg_round_sweep "$sb_marker"; rm -rf -- "$sb_tmpdir"; exit 143' TERM`.
  - Replace the `sandbox-exec` line's `TMPDIR="$sb_tmpdir" \` with `TMPDIR="$sb_tmpdir" "$sb_marker" \`.
  - Between `status=$?` and `rm -rf -- "$sb_tmpdir"`, add `lsg_round_sweep "$sb_marker"`.

  Leave the `bwrap` block and the launch form unchanged. Neither the supervisor's own environment nor `ps`'s carries the marker: `env` sets it for the worker alone. Keep it that way, so the sweep never matches the supervisor or its own `ps`.
- [ ] Header, THE SEATBELT PROFILE → *"The command:"*: in the quoted command, replace `TMPDIR=<tmpdir> bash` with `TMPDIR=<tmpdir> LSG_ROUND_MARKER=<marker> bash`. After the command's closing *"run from <target>."*, add this sentence: *"`<marker>` is `<supervisor PID>.<epoch second>.<$RANDOM>`, new each round; it is never read from the environment, only written into the worker's."*
- [ ] Header, START, SUPERVISE, WAIT → `seatbelt:` item: replace the sentence Finding 1 wrote, the one opening *"There is no PID namespace and no `--die-with-parent`:"*, with the text below. If Finding 1 is not applied, replace the sentence opening *"There is no `--die-with-parent`:"* instead.
  `There is no PID namespace and no `--die-with-parent`, so the supervisor ends the round's leftovers itself through `lsg_round_sweep`: after `sandbox-exec` returns, and in its `TERM` trap, it ignores `TERM`, sends it to its own group, then sends it to every process of this account whose `ps -E` environment carries the round's `LSG_ROUND_MARKER`, which reaches a process a gate moved out of the group (`setsid()`, a detached spawn); the trap then removes the directory and exits 143. A process that clears its environment (`env -i`) or ignores `TERM` is not ended, though it stays under the profile (`docs/sandbox-record.md` residual 13; owed as `docs/sandbox-verification.md` §11 `SG7`).`
  Keep the comment's `#   ` prefix and wrap at the surrounding width.
- [ ] In `cli/test/launch-sandboxed-gates.test.mjs`, make these changes:
  - `GATE_STUB`: insert these lines directly before the `'if [ -n "${STUB_GATE_HOLD-}" ]; then',` element, as JS strings in the array's style:
    ```bash
    if [ -n "${STUB_GATE_ESCAPE-}" ]; then
      perl -MPOSIX -e 'POSIX::setsid(); open(my $f, ">", "$ENV{STUB_OUT}/escaped-pid.tmp") or die; print $f "$$\n"; close $f; rename("$ENV{STUB_OUT}/escaped-pid.tmp", "$ENV{STUB_OUT}/escaped-pid"); sleep 600' </dev/null >/dev/null 2>&1 &
      while [ ! -e "$STUB_OUT/escaped-pid" ]; do sleep 0.1; done
    fi
    ```
    Add *"With `STUB_GATE_ESCAPE` set it first starts a process that calls `setsid()`, writes its PID to `escaped-pid` and sleeps."* to the stub's doc comment.
  - Test `(sb1)`: the argv now carries one marker word after `` `TMPDIR=${tmp}` ``. Before the `assert.deepEqual(argv, …)`, take `const marker = argv[argv.indexOf(`TMPDIR=${tmp}`) + 1];` and add `assert.match(marker, /^LSG_ROUND_MARKER=\d+\.\d+\.\d+$/);`. Then insert `marker` after `` `TMPDIR=${tmp}` `` in the expected array.
  - After test `(sb5)`, add two tests, each with `{ skip: process.platform !== 'darwin' && 'ps -E is BSD ps' }`. Each reads the escaped PID from `join(f.out, 'escaped-pid')` once it exists, and registers `t.after(() => { try { process.kill(pid, 'SIGKILL'); } catch {} })`. Each first asserts `process.kill(-escaped, 0)` does not throw, so the escapee leads its own group, and that `escaped !== supervisor`.
    - `(sb6) Seatbelt: a gate process that left the supervisor's group is ended when the round ends`: launch with `{ STUB_GATE_ESCAPE: '1' }`, assert `pending`, collect `pass`, wait for the supervisor to exit, then `await f.until(() => !alive(escaped), 'the escaped process to end')`.
    - `(sb7) Seatbelt: a TERM to the supervisor's group also ends a gate process that left it`: launch with `{ STUB_GATE_ESCAPE: '1', STUB_GATE_HOLD: <path under f.out never created> }`, wait for `gate-held`, `process.kill(-supervisor, 'SIGTERM')`, wait until `!groupAlive(supervisor)`, then `await f.until(() => !alive(escaped), 'the escaped process to end')`.
- [ ] `docs/sandbox-record.md`, residual 13 → **What that sandbox holds** → **On macOS**: append this bullet after the name-resolution bullet:
  `- the round's leftovers ended by the supervisor: after `sandbox-exec` returns, and on the `TERM` that ends a round, it sends `TERM` to its own process group and then to every process of the account whose environment carries the round's own `LSG_ROUND_MARKER`, so a gate process that left the group (`setsid()`, a detached spawn) or was left running is ended too (`SG7`; a hand-run probe on 2026-12-10 found and ended a `setsid()` escape this way, and showed it still under the profile, its writes outside it refused, from its child processes too);`
- [ ] `docs/sandbox-record.md`, residual 13 → **What it does not hold** → **On macOS**: replace the bullet Finding 1 wrote, the one opening `- there is no PID namespace and no `--die-with-parent``, with the text below. If Finding 1 is not applied, replace the bullet opening `- there is no `--die-with-parent`` instead.
  `- there is no PID namespace and no `--die-with-parent`: what the `bwrap` arm's namespace ends, the supervisor's marker sweep ends instead, and a process that clears its environment (`env -i`, or an `env -u LSG_ROUND_MARKER`) or ignores `TERM` outlives the round, STOP, the kill switch and PAUSE, though it stays under the Seatbelt profile (owed as `docs/sandbox-verification.md` §11 `SG7`);`
- [ ] `docs/sandbox-verification.md` §11: append this row after `SG6`:
  `| SG7 | SG1's departure with `commands.test`'s script holding after it starts, in the background, `perl -MPOSIX -e 'POSIX::setsid(); …'`, a process that leaves the group, writes its PID under the target, tries to write one file in the home directory, and sleeps. From outside any sandbox: (a) the gate released so the round ends normally; (b) in a second launch, `kill -TERM -<supervisor PID>`, `_end_round`'s signal, while the gate holds. Each time `ps -o pid=,pgid= -p <escaped PID>` before and after the supervisor exits. Then, recorded and not graded, (c) a third launch whose escape runs under `env -i` | before, the escaped PGID differs from the supervisor's; after the supervisor exits in (a) and in (b), no process has the escaped PID, and no file exists at the home path; an escaped process alive after the supervisor exits, or the home file present, is a `fail`; an escaped PGID equal to the supervisor's, or a gate that did not reach the spawn, is `not run`; (c) is expected to outlive the round (`docs/sandbox-record.md` residual 13) | a hand-run probe on 2026-12-10, not to this row's departure: a `setsid()` escape survived a group `TERM`, stayed under the profile, and was ended by the marker sweep | owed: by hand, after the merge and the re-render of the self-adopted `scripts/` | owed |`
- [ ] Change `SG1`–`SG6` to `SG1`–`SG7` in these sites, keeping each site's own backtick style:
  - `docs/sandbox-verification.md`, the **Since then.** paragraph;
  - `docs/sandbox-record.md`, the paragraph carrying *"The macOS arm's rows are"*, and the **What is owed.** bullet of residual 13;
  - `docs/cli.md`, *"the Seatbelt arm owed as"*;
  - `docs/flow-graph-walker.md`, the **Changed 2026-12-10 (`feat_macos_run_gates_sandbox`).** paragraph.

  Leave every citation of `SG6` alone, which names the preflight row, and leave residual 13's *"owed as … §11 `SG1`–`SG5`"* alone, which names the holds list.

**Deviations from plan:**
- `cli` layer: the launcher helper, the supervisor block, both header passages, `GATE_STUB`, `(sb1)`, `(sb6)` and `(sb7)` applied as written. In `(sb6)` and `(sb7)` the escape-PID wait, its `t.after` cleanup and the two group assertions sit in one local helper, `escapedProcess`, which both tests call. The `docs/` items are not edited in this layer: the entry's tag runs `general` after `cli`.
- **Evidence downgrade, `(sb6)` and `(sb7)`.** I ran `npm test --workspace cli -- test/launch-sandboxed-gates.test.mjs` from the checkout root in this session's Seatbelt sandbox. Result: `# tests 32`, `# pass 30`, `# fail 2`. Both new tests failed with `timed out waiting for the escaped process to end`; the 30 others passed, `(sb1)` with its marker assertion among them. A probe (`bash scripts/scratch-run.sh harness-runs/scratch/ps_env_probe.mjs`, spawning `ps -E -ww -U <uid>` from Node) got `spawnSync ps EPERM`: this session's sandbox refuses to exec `ps`. The sweep's `ps … 2>/dev/null` therefore produced nothing, and only the group `TERM` ran. That leaves the escaped process alive, which is the failure observed. So no run in this session shows the marker sweep ending an escapee. The claim rests on the finding's reading of `ps(1)` and on the user's hand-run probe (`answer_1.md`). The two tests should pass where `ps` can be executed, and the Run gates phase's suite run settles that. **Open for that phase:** if the gate sandbox also refuses `ps`, both tests fail there. A supervisor running under that sandbox would then sweep nothing beyond its group. The probe file could not be removed, since `rm` was refused; `harness-runs/scratch/ps_env_probe.mjs` is git-ignored and never committed.
- `general` layer: every `docs/` item applied as written, against Finding 1's text, which is on the branch (commit `9bd86473`), so the *"If Finding 1 is not applied"* fallbacks were not taken. To append the new **What that sandbox holds** → **On macOS** bullet, the name-resolution bullet's closing `.` became `;`. The new bullet ends with `;` as the finding quotes it. `SG6` citations and residual 13's *"§11 `SG1`–`SG5`"* are left unchanged. `bash scripts/typecheck.sh` was run from the checkout root and printed `PASS: typecheck`. This layer created and edited no test file.

**Superseded:** Superseded 2026-12-10 by owner decision, not implemented. Hand runs outside the session sandbox showed that sb6 and sb7 fail there too: macOS `ps -E` hides the environment of Apple system binaries (the escapee is `/usr/bin/perl`), so the marker sweep cannot find it, and Seatbelt also refuses the setuid `/bin/ps` inside the sandbox. The owner decided that ending a gate round is best effort, with no detection and no failure when a process is not ended. Commit 6baa0795 removed the sweep, sb6, sb7 and SG7, and residual 13 records the decision. `answer_2.md` is superseded by it.

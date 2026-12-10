# Architecture review — iteration 1

Reviewed: `harness-runs/test_fix_plans/feat_macos_run_gates_sandbox_task_round_1.md` and its `finding_1.md` and `finding_2.md`, against `harness-runs/test_run_logs/feat_macos_run_gates_sandbox/task_round_1.log`.

**Iteration 0's Must Fix is resolved.** `finding_1.md` → **Fix.** now has a required bullet, **The header's coverage statement (required).** It requires the `Not covered` paragraph of `cli/test/launch-sandboxed-gates.test.mjs` to say three things: that `(sb6)` and `(sb7)` skip wherever `ps` is refused, why (Seatbelt refuses a set-uid binary in a sandboxed process), and that the coverage is owed instead in `docs/sandbox-verification.md` §11 `SG7` (`docs/sandbox-record.md` residual 13). That meets `.claude/context/conventions.md` → `## The testing bar`.

**Layer placement holds.**

- The `ps` probe, both `skip` changes and the header sentence go in `cli/test/launch-sandboxed-gates.test.mjs`. The sweep's stderr report and its comments go in `cli/templates/scripts/launch-sandboxed-gates.sh`. Both files are under the `cli` layer's path.
- The plan leaves the self-adopted `scripts/` copy alone. That matches `.claude/context/cli.md`: a template changes what an adopter receives.
- The measured fact goes into `docs/sandbox-record.md` and `docs/sandbox-verification.md`. `.claude/context/conventions.md` → `### Where a new responsibility goes` makes `docs/` its only home.
- The tags are correct. `_(layer: cli, general)_` lists the layers in configured order with the catch-all last, and `_(layer: cli)_` is the other.

**Nothing crosses a layer boundary.**

- The probe uses the `node:` builtin `spawnSync` with a fixed argument vector (`.claude/context/cli.md` → *Every child process is spawned with a fixed argument vector*). `node:child_process` is not imported in the file today, so the new import adds no duplicate.
- The new stderr line uses the launcher's existing `launch-sandboxed-gates.sh: ` prefix.
- The line cites a document of record in a shipped message. The launcher already does this with `docs/cli.md §6`, so this is not new.
- The sweep returns 0 after `sandbox-exec` has returned. By then the launch side no longer reads the supervisor's `errfile`.

**Every site anchor resolves in the current tree:**

- `lsg_round_sweep`
- `done < <(ps -E -ww -U "$UID" 2>/dev/null)`
- `A \`ps\` that fails sweeps nothing more.`
- the header's `seatbelt:` paragraph
- `alive` / `groupAlive`
- `(sb6)` / `(sb7)` at their `skip` options
- residual 13
- the `| SG7 |` row

**The other checks pass.**

- No finding asks for a test run, a gate run or a test-file run (`plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4). The "hand run" in the `SG7` edit is text to be recorded in the row for the owner, not a run the unit makes.
- No quoted log line carries an absolute checkout-root or home-directory path.
- Task data appears only between the markers or as the attributed `**Authorised by:**` quotation.
- No line outside the markers fails `plugin/instructions/untrusted_input.md` → `## The laundering check`.

## Should Fix
1. **`finding_1.md` still quotes the measured probe's command with elisions** (carried over from iteration 0's Should Fix 1, which this revision did not address).
   - The residual-13 bullet and the `SG7` *Prior result* cell are each to record "the command". The plan gives that command as `sandbox-exec -p '…' /bin/bash -c '… /bin/ps -E -ww -U "$UID" …'`.
   - `.claude/context/conventions.md` → `## Documents of record` requires a measured fact to state the exact command, so that a later version behaving differently can be detected.
   - An implementer who copies the plan's text would record an elided command in two documents of record.
   - Fix: quote the full command as the answer records it, or tell the implementer to copy the command verbatim from the answer's own record rather than from this paraphrase. Outside the architecture lens, so it does not gate.

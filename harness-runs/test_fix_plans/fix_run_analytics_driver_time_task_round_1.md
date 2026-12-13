# Test Fix Plan: fix_run_analytics_driver_time — task round 1

## Context

- **Branch:** `fix_run_analytics_driver_time`
- **Log:** `harness-runs/test_run_logs/fix_run_analytics_driver_time/task_round_1.log` (commit `97102738`), with its timing sidecar `harness-runs/test_run_logs/fix_run_analytics_driver_time/task_round_1.full.tests.tsv`.
- **Earlier logs:** none.
- **Summary:** the typecheck gate passed, and the test gate failed only at run-gates gate 4 (`FAIL  4 npm test (exit 1, 4602 s)`; `# pass 4752`, `# fail 4`, `# cancelled 9`), where every failure is a time limit that expired far later than it was set to.

**Why nothing here is fixable on the branch.**

- **The timers fired many minutes late.** A 120 s `runBash` limit ended its case after 1119 s (2599), and another after 1086 s (`watcher-remote-job.test.mjs` subtest 4). A 120 s polling deadline checked every 100 ms ended its case after 1086 s (2595). The nine 1800 s file limits were reported after 2012 s to 2580 s, between 212 s and 780 s late. A hung command cannot delay the test process's own timer; that process was itself not running. The likeliest cause is the host sleeping, or being suspended, during the suite.
- **Files the branch cannot affect failed the same way.** `test/wrapper-clone-arm.test.mjs` and `test/wrapper-clone-config-refusal.test.mjs` drive `commit-on-branch.sh`, `push-branch.sh` and `refresh-branch.sh`, never the watcher or the analytics scripts. The branch changed neither those files, those three scripts, `lib/harness-run-lib.sh`, nor anything under `cli/test/helpers/`. On an earlier dev run (`<home>/Work/devscene/harness-runs/test_run_logs/dev/analyze-graphscene-docs.full.tests.tsv`) they passed in 93.0 s and 37.6 s.
- **The branch's watcher change has no wait in it.** The branch does change `cli/templates/scripts/autonomous-watcher.sh`, which the other seven files drive. The addition is `record_work_event`: one `date`, one `printf` appended to a file, and always `return 0`. Other suites that launch through the same code passed this round, among them `watcher-planning-driver`, `watcher-keep-awake`, `watcher-run-analytics`, `watcher-stall-host-sleep` and `watcher-push-refusal`.

**What the park answer adds.** `harness-runs/clarifications/fix_run_analytics_driver_time/answer_1.md` reports that "The host's power log shows it slept from 18:41:34 to 19:20:40 on 2026-12-13 (lid closed, on battery)", that the host is awake again, and that no code changes. This agrees with the diagnosis above: the watcher log quoted in entry 8 stops at 18:41:28, six seconds before the reported sleep. No entry is converted to a fix.

**What is not established.** The sleep interval is the operator's reading of the power log; this run did not read that log itself. The branch's own new suite, `cli/test/watcher-work-intervals.test.mjs`, did not complete, so this round gives no passing evidence for it. The re-run below has to supply that.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop: its entries, in this order, are the units the loop walks. `[ ]` markers elsewhere in this plan are informational only.

None. No failure in this round's log is fixable on this branch (see `## Not fixable on this branch`).

## Must Fix

None.

## Not fixable on this branch

**Reason, for every entry:** a host resource. The machine stopped running the test process for long stretches, so its time limits expired (`## Context`). Raising the limits would weaken the tests to hide a host condition, so no finding plans it.

**Operator's remedy, for every entry:** run the gates for this branch again on a host that stays awake throughout (on mains power, lid open, system sleep off) and is not running another full suite. If the host's power log shows no sleep between about 18:41 and 19:20 on 2026-12-13, or the same tests time out again on an awake host, this diagnosis is wrong and the failures need a new one, starting with `watcher-work-intervals.test.mjs`.

1. **`test/watcher-placeholder-host.test.mjs`, file-level** — `not ok 220`, `error: 'test timed out after 1800000ms'`, `duration_ms: 2579792.422542`.
2. **`test/watcher-remote-dispatch.test.mjs`, file-level** — `not ok 223`, `error: 'test timed out after 1800000ms'`, `duration_ms: 2507692.131792`.
3. **`test/watcher-remote-job.test.mjs`, subtest of 2554** — `not ok 4 - a relaunch held off past the reset -> the in-job wait bound fires, wait-poller`, `error: 'kill EPERM'`, `duration_ms: 1086152.339042`. The stack runs from `Timeout.<anonymous>` through `stop` to `killGroup` in `cli/test/helpers/fixture.mjs`, so the 120 s limit had already expired and the error came from the clean-up after it.
   - `EPERM` is the code for `Operation not permitted`, a sandbox-refusal signature, but no refused path or host is named. The call signals the test's own child process group. macOS also answers `EPERM` for a group holding only exited, unreaped processes, as `harness-runs/test_fix_plans/feat_flow_host_claude_executor_task_round_1/finding_1.md` records. That is the likelier source here, though the log does not prove it.
   - If it was a sandbox refusal, the documented remedies are a `sandbox.allowedDomains[]` entry, which concerns network hosts and would not help here, or the opt-out `sandbox.optOut` with its `reason`, followed by `init --upgrade`. Re-run first; nothing here justifies the opt-out.
4. **`test/watcher-remote-job.test.mjs`, parent test** — `not ok 2554 - usage: a short reset is waited out in the job, a reset past the deadline goes to the poller`, `error: '1 subtest failed'`. Its one failing subtest is entry 3.
5. **`test/watcher-remote-job.test.mjs`, file-level** — `not ok 224`, `error: 'test timed out after 1800000ms'`, `duration_ms: 2465487.736166`.
6. **`test/watcher-review-drop-payloads.test.mjs`, file-level** — `not ok 226`, `error: 'test timed out after 1800000ms'`, `duration_ms: 2397670.884292`.
7. **`test/watcher-run-profile.test.mjs`, file-level** — `not ok 228`, `error: 'test timed out after 1800000ms'`, `duration_ms: 2288393.254208`.
8. **`test/watcher-stall-reset-payloads.test.mjs`** — `not ok 2595 - (S2) a .claude/settings.json committed with a hook is refused, and the working-tree file is not installed`, `the session did not hang within 120000 ms`, `duration_ms: 1086105.679583`. The watcher log it quotes stops after `2026-12-13T18:41:28 [watcher] copied the prompt`, 14 s after its first line, before any session launch and so before the branch's new code runs.
9. **`test/watcher-stall-reset-payloads.test.mjs`, file-level** — `not ok 233`, `error: 'test timed out after 1800000ms'`, `duration_ms: 2157068.372084`.
10. **`test/watcher-work-intervals.test.mjs`** — `not ok 2599 - a first launch leaves one start and one stop, stamped in UTC, and a review launch after it adds a second pair`, `runBash timed out after 120000 ms: bash -c . "$1" status >/dev/null`, `duration_ms: 1119205.244958`. No assertion about the intervals file failed.
11. **`test/watcher-work-intervals.test.mjs`, file-level** — `not ok 235`, `error: 'test timed out after 1800000ms'`, `duration_ms: 2066819.684541`.
12. **`test/wrapper-clone-arm.test.mjs`, file-level** — `not ok 242`, `error: 'test timed out after 1800000ms'`, `duration_ms: 2016767.415`.
13. **`test/wrapper-clone-config-refusal.test.mjs`, file-level** — `not ok 243`, `error: 'test timed out after 1800000ms'`, `duration_ms: 2012278.275708`.
14. **Gate 4 itself** — `FAIL  4 npm test (exit 1, 4602 s)`. This is the aggregate of entries 1 to 13.

Park answer consumed: harness-runs/clarifications/fix_run_analytics_driver_time/answer_1.md

## Source failures

Every failure is *new this round*: this is round 1, with no earlier log to compare against.

**Gate `typecheck` (commands.typecheck)** — `exited 0`. No failures.

**Gate `test` (commands.test)** — `exited 1`:

| Failure | Maps to | Class |
|---|---|---|
| 220 `watcher-placeholder-host.test.mjs` (file timeout) | Not fixable, entry 1 | new this round |
| 223 `watcher-remote-dispatch.test.mjs` (file timeout) | Not fixable, entry 2 | new this round |
| 2554, subtest 4 (`watcher-remote-job.test.mjs`) | Not fixable, entry 3 | new this round |
| 2554, parent test (`watcher-remote-job.test.mjs`) | Not fixable, entry 4 | new this round |
| 224 `watcher-remote-job.test.mjs` (file timeout) | Not fixable, entry 5 | new this round |
| 226 `watcher-review-drop-payloads.test.mjs` (file timeout) | Not fixable, entry 6 | new this round |
| 228 `watcher-run-profile.test.mjs` (file timeout) | Not fixable, entry 7 | new this round |
| 2595 (`watcher-stall-reset-payloads.test.mjs`) | Not fixable, entry 8 | new this round |
| 233 `watcher-stall-reset-payloads.test.mjs` (file timeout) | Not fixable, entry 9 | new this round |
| 2599 (`watcher-work-intervals.test.mjs`) | Not fixable, entry 10 | new this round |
| 235 `watcher-work-intervals.test.mjs` (file timeout) | Not fixable, entry 11 | new this round |
| 242 `wrapper-clone-arm.test.mjs` (file timeout) | Not fixable, entry 12 | new this round |
| 243 `wrapper-clone-config-refusal.test.mjs` (file timeout) | Not fixable, entry 13 | new this round |
| run-gates gate 4 `npm test` (exit 1) | Not fixable, entry 14 | new this round |

Entries 1 to 13 match the log's `# fail 4` plus `# cancelled 9`.

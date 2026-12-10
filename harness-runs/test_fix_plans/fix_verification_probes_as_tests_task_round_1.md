# Test Fix Plan: fix_verification_probes_as_tests — task round 1

## Context

- **Branch:** `fix_verification_probes_as_tests`
- **Log:** `harness-runs/test_run_logs/fix_verification_probes_as_tests/task_round_1.log` (commit `273649c3`), with its timing sidecar `harness-runs/test_run_logs/fix_verification_probes_as_tests/task_round_1.full.tests.tsv`.
- **Earlier logs:** none. This is round 1, so every failure below is classed *new this round*, with no earlier round to compare against.
- **Summary:** the typecheck gate passed (`== run-test-suite.sh: gate typecheck exited 0 ==`). The test gate failed only at run-gates gate 4 (`FAIL  4 npm test (exit 1, 4657 s)`; `# fail 38`, `# cancelled 2`), and all 38 failures are wall-clock budget overruns in watcher- and remote-run fixture tests. None of them is an assertion about this branch's change.

**Why nothing here is fixable on the branch.** Measured against the current tree:

- **The branch's diff cannot reach these tests.** Outside `harness-runs/`, the branch changed only `cli/templates/claude/context/conventions.md`, `plugin/agents/architecture-reviewer.md`, `plugin/agents/task-plan-reviewer.md`, `plugin/agents/task-plan-writer.md`, `plugin/instructions/probe_route.md`, `devscene.config.json` (new `treeGuards` entries only) and the new `cli/test/probe-becomes-test-corpus.test.mjs`. The new test only reads files: its imports are `node:assert/strict`, `node:fs` `readFileSync`, `node:path` and `node:test`, and the sidecar records it at `pass 0.0` s. None of the 9 failing files, `cli/test/helpers/fixture.mjs` or `cli/templates/scripts/**` was touched.
- **The failures are budget overruns.** 34 failures are `runBash timed out after 120000 ms` (one is `240000 ms`) on a fixture's first watcher `tick`, raised from `stop` in `cli/test/helpers/fixture.mjs` (`timer = setTimeout(() => stop(\`runBash timed out after ${timeoutMs} ms: ${argv}\`), timeoutMs)`). Two more are the same overrun seen through a different helper: `the session did not hang within 120000 ms` and `pass 1 did not return within 120000 ms`. The two file-level failures are `test timed out after 1800000ms`. The remaining two are the parent and subtest of `watcher-remote-dispatch.test.mjs`'s review test (2448 and its subtest 2), downstream of the same overrun.
- **The host was slow for every process, not one code path.** The watcher's own timestamps show ordinary git steps taking tens of seconds each. One example: `2026-12-10T11:07:12 [watcher] creating the working copy for 'feat_x' via create-worktree.sh` → `2026-12-10T11:08:03 … copied the prompt` → `2026-12-10T11:08:27 … committed the task prompt` → `2026-12-10T11:09:05 … launching headless run`. Files that passed and that the branch also never touched slowed down by the same factor. Compare this round's sidecar with the dev branch's earlier full-run record (`<home>/Work/devscene/harness-runs/test_run_logs/dev/analyze-graphscene-docs.full.tests.tsv`):

  | File | Dev run | This round |
  |---|---|---|
  | `test/remote-control.test.mjs` | 415.8 s | 1779.8 s, 0 failed |
  | `test/remote-control-review.test.mjs` | 405.5 s | 1307.3 s, 0 failed |
  | `test/remote-run.test.mjs` | 470.4 s, pass | 3578.9 s |
  | `test/watcher-review-drop-payloads.test.mjs` | 293.3 s, pass | 3596.3 s |
  | `test/watcher-placeholder-host.test.mjs` | 243.9 s, pass | 1598.9 s |
  | `test/watcher-remote-dispatch.test.mjs` | 191.6 s, pass | 1664.7 s |

  The whole suite took `# duration_ms 4652201.836417` (about 77 minutes).

- **No sandbox refusal is involved.** The log carries no `Operation not permitted`, `Read-only file system`, proxy `403` or `Could not resolve host`. The `HR_SANDBOX_REFUSAL=` text in tests 2539 and 2542 is a stub the test planted on purpose, not a refusal.

The cause is a host resource (CPU and I/O contention on the machine that ran the suite), which lies outside the tree. Every failure is therefore recorded under `## Not fixable on this branch`. Raising the tests' budgets to absorb a loaded host would weaken them to hide an environment condition, so no finding plans it.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop: its entries, in this order, are the units the loop walks. `[ ]` markers elsewhere in this plan are informational only.

None. No failure in this round's log is fixable on this branch (see `## Not fixable on this branch`).

## Must Fix

None.

## Not fixable on this branch

The reason and remedy below apply to every entry in this section.

**Reason:** a host resource. The watcher fixture's first pass overran its 120 s budget (240 s for 2372) because the host ran every process several times slower than on the dev run. The overrun did not come from code in this tree. The branch's diff touches nothing these tests exercise (`## Context`).

**Operator's remedy:** re-run the gates for this branch on an unloaded host, with no other test suite, autonomous run or heavy job sharing the machine. If the same tests still overrun on an idle host, report it as a dev-branch defect in the watcher launch path. It is not a defect of this branch.

1. **`test/remote-run.test.mjs`, file-level** — `not ok 134 - test/remote-run.test.mjs` / `failureType: 'testTimeoutFailure'` / `error: 'test timed out after 1800000ms'`.
2. **`test/watcher-headless-qa-skip.test.mjs`**, every test the log names fails with `runBash timed out after 120000 ms: bash -c . "$1" status >/dev/null` … `tick; wait _ …/devscene-scripts/autonomous-watcher.sh`:
   - `not ok 2320 - phases.qa true: a local task launch, then a user_review launch on the same branch`
   - `not ok 2321 - phases.qa true: a local docs launch gets neither the clause nor the detail`
   - `not ok 2322 - phases.qa false: a local task launch, then a user_review launch on the same branch`
   - `not ok 2323 - phases.qa false: a local docs launch gets neither the clause nor the detail`
3. **`test/watcher-keep-awake.test.mjs`**, each with `runBash timed out after 120000 ms: bash -c . "$1" status >/dev/null`:
   - `not ok 2324 - (a)(c) macOS: caffeinate waits on the engine's own pid, is gone once the session is, and stays off the stream`
   - `not ok 2326 - the driver's default probe is silent: off, no keep-awake line, and an exit 3 is failed as under a hold`
   - `not ok 2327 - (d) execution.keepAwake false takes no hold, logs nothing, and status names it`
   - `not ok 2331 - (j) WSL2: one not-holding line naming WSL2, and no tool invoked`
4. **`test/watcher-placeholder-host.test.mjs`**:
   - `not ok 2366 - a planted .git/commondir in the clone refuses the resume`: `runBash timed out after 120000 ms`
   - `not ok 2367 - an empty 0644 .git/config.worktree in the clone passes the launch check, and the resume launches`: `runBash timed out after 120000 ms`
   - `not ok 2368 - after a launch the manifest lists exactly the absent denyWrite paths, glob expansions included, and --add-dir .mcp.json paths`: `runBash timed out after 120000 ms`
   - `not ok 2369 - a launch-recorded leftover at a sibling's .git/commondir is swept by the next pass-start sweep`: `runBash timed out after 120000 ms`
   - `not ok 2372 - with the seam off no manifest is written, two runs launch, and status prints the resolved cap`: `runBash timed out after 240000 ms`
   - `not ok 2373 - (1) a recorded leftover <scriptsDir>/.git is swept at the pass start and the drop launches`: `runBash timed out after 120000 ms`
   - `not ok 2374 - (2) a recorded leftover .git/commondir is kept while its run is live and swept after the watchdog kill`: `the session did not hang within 120000 ms`. The watcher log it quotes only reaches `launching headless run for 'feat_x' (engine=task)` at `11:09:05`, 113 s after its first line at `11:07:11`, so the session was launched too late to be observed hanging.
   - `not ok 2378 - (5) a recorded .git/commondir with content is kept and the parked resume is refused by the launch check`: `runBash timed out after 120000 ms`
5. **`test/watcher-remote-dispatch.test.mjs`**:
   - `not ok 2443 - the usage hold and the cap do not gate a remote drop; the kill switch still defers it`: `runBash timed out after 120000 ms`
   - `not ok 2446 - a task re-drop is refused by the one-live-copy rule, and proceeds once the copy and branch are gone`: `runBash timed out after 120000 ms`
   - `not ok 2448 - a remote review drop fast-forwards, commits, pushes and dispatches; a refused re-push blocks`: `failureType: 'subtestsFailed'` / `error: '2 subtests failed'`. Its subtests:
     - `not ok 1 - the review is committed on top of the job commit and dispatched`: `runBash timed out after 120000 ms`
     - `not ok 2 - a review whose push is refused, then re-dropped identically, never dispatches`: `a refused push was followed by a dispatch` / `1 !== 2`. This subtest follows subtest 1 on the same fixture. Subtest 1's pass was killed mid-flight at the timeout, so the dispatch count subtest 2 asserts on started from a state the timeout left behind.
6. **`test/watcher-review-drop-payloads.test.mjs`**:
   - `not ok 2492 - a clean reused clone launches, with the review placed and left uncommitted`: `runBash timed out after 120000 ms`
   - `not ok 2493 - (L2) a nested repository's own core.fsmonitor behind a gitlink is never run: the drop launches`: `runBash timed out after 120000 ms`
   - `not ok 2494 - (L3) a core.fsmonitor in the clone's submodule config is never run: the drop launches`: `runBash timed out after 120000 ms`
   - `not ok 2495 - (L5) a committed .claude/settings.json change, the working-tree file untouched, is refused`: `runBash timed out after 120000 ms`
   - `not ok 2496 - (L6) an untracked githooks/post-checkout is refused`: `runBash timed out after 120000 ms`
   - `not ok 2497 - (L8) a user_reviews directory that is a symlink out of the clone is refused, and nothing is written outside`: `runBash timed out after 120000 ms`
   - `not ok 2498 - (L9) a forged base: the local default-branch refs pointed at a payload tip do not pass it`: `runBash timed out after 120000 ms`
   - `not ok 2499 - (L10) a session-written .claude/settings.json hidden by a skip-worktree bit in the clone's index is refused`: `runBash timed out after 120000 ms`
   - `not ok 219 - test/watcher-review-drop-payloads.test.mjs`, file-level: `failureType: 'testTimeoutFailure'` / `error: 'test timed out after 1800000ms'`
7. **`test/watcher-run-profile.test.mjs`**, each with `runBash timed out after 120000 ms`:
   - `not ok 2510 - a task drop launches on a per-run copy at hr_run_profile_file: the base plus the clone's exact entries`
   - `not ok 2511 - a launch outside job mode records the per-run copy's absolute path as the record's run_profile`
   - `not ok 2514 - another live linked worktree's .git pointer is in the clone run's per-run copy`
   - `not ok 2515 - on a placeholder host a clone's per-run copy re-roots the base's trio globs at every other sibling`
   - `not ok 2516 - with the seam off a clone's per-run copy is the base plus today's entries, the trio globs kept`
8. **`test/watcher-sandbox-refusal.test.mjs`**, each with `runBash timed out after 120000 ms`. The `HR_SANDBOX_REFUSAL=` lines in 2539 and 2542 are the test's planted probe stub, not a sandbox refusal of the run:
   - `not ok 2539 - (b) a taken sandbox.optOut exempts the drop: the stub is launched`
   - `not ok 2541 - (d) the helper's default probe launches the stub`
   - `not ok 2542 - (e) a drop sent to GitHub Actions never consults the probe and is dispatched`
9. **`test/watcher-stall-host-sleep.test.mjs`**:
   - `not ok 2548 - (d) a missing or non-integer last-pass file records no wake and never defers a kill`: `pass 1 did not return within 120000 ms`. The watcher log it quotes shows `creating the working copy` at `11:07:48`, `copied the prompt` at `11:08:36` and `committed the task prompt` at `11:09:14`, and never reaches the launch.
10. **Gate 4 itself** — `FAIL  4 npm test (exit 1, 4657 s)` / `npm error Lifecycle script \`test\` failed with error:`. This is the aggregate of entries 1–9. The suite also reports `# cancelled 2`. The log names no cancelled test; the two in-flight tests the file-level timeouts in entries 1 and 6 interrupted are the likely ones.

**Park answer (Q1).** `harness-runs/clarifications/fix_verification_probes_as_tests/answer_2.md` chose option A, a re-run with no code change. It attributes the overruns to a concurrent full-suite run: "another run's Run gates round (feat_macos_run_gates_sandbox) ran its full test suite at the same time, about 10:25 to 11:35, and its test gate failed on time as well." That window covers the watcher timestamps quoted in entries 4 and 9 (`11:07`–`11:09`). The answer authorises no fix on this branch, so no entry is converted and every entry above stays not fixable.

Park answer consumed: harness-runs/clarifications/fix_verification_probes_as_tests/answer_2.md

## Source failures

Every failure is *new this round* (round 1, no earlier log).

**Gate `typecheck` (commands.typecheck)** — `exited 0`. No failures.

**Gate `test` (commands.test)** — `exited 1`, via run-gates `- 4 npm test`:

| Failure | Maps to | Class |
|---|---|---|
| run-gates gate 4 `npm test` (exit 1) | Not fixable, entry 10 | new this round |
| 134 `test/remote-run.test.mjs` (file timeout) | Not fixable, entry 1 | new this round |
| 2320, 2321, 2322, 2323 (`watcher-headless-qa-skip.test.mjs`) | Not fixable, entry 2 | new this round |
| 2324, 2326, 2327, 2331 (`watcher-keep-awake.test.mjs`) | Not fixable, entry 3 | new this round |
| 2366, 2367, 2368, 2369, 2372, 2373, 2374, 2378 (`watcher-placeholder-host.test.mjs`) | Not fixable, entry 4 | new this round |
| 2443, 2446, 2448 with its subtests 1 and 2 (`watcher-remote-dispatch.test.mjs`) | Not fixable, entry 5 | new this round |
| 2492, 2493, 2494, 2495, 2496, 2497, 2498, 2499 and 219 file timeout (`watcher-review-drop-payloads.test.mjs`) | Not fixable, entry 6 | new this round |
| 2510, 2511, 2514, 2515, 2516 (`watcher-run-profile.test.mjs`) | Not fixable, entry 7 | new this round |
| 2539, 2541, 2542 (`watcher-sandbox-refusal.test.mjs`) | Not fixable, entry 8 | new this round |
| 2548 (`watcher-stall-host-sleep.test.mjs`) | Not fixable, entry 9 | new this round |

Count check: 1 + 4 + 4 + 8 + 3 + 9 + 5 + 3 + 1 = 38, matching the log's `# fail 38` and the sidecar's per-file failed counts.

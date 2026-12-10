# Test Fix Plan: chore_run_gates_round_end_best_effort — task round 1

## Context

- **Branch:** `chore_run_gates_round_end_best_effort`
- **Log:** `harness-runs/test_run_logs/chore_run_gates_round_end_best_effort/task_round_1.log`
- **Summary:** The typecheck gate passed (`exited 0`); the test gate failed (`exited 1`) on gate 4 (`npm test`) alone, through two cases of `cli/test/launch-sandboxed-gates.test.mjs` that both throw `EPERM` reading the operator's real `~/.ssh` — a read the run's own sandbox refuses — so neither is fixable on the branch.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop; `[ ]` markers anywhere else in this plan are informational only.

None — every failure in this round is listed under `## Not fixable on this branch`.

## Must Fix

None.

## Not fixable on this branch

### (sb1) a Seatbelt run is pending, collected by --wait, under the expected profile, with a private TMPDIR it removes

Quoted from the log (gate 4, `npm test`):

```
not ok 735 - (sb1) a Seatbelt run is pending, collected by --wait, under the expected profile, with a private TMPDIR it removes
  location: 'cli/test/launch-sandboxed-gates.test.mjs:1039:1'
  error: "EPERM: operation not permitted, lstat '<home>/.ssh'"
  stack: |-
    realpathSync (node:fs:2791:29)
    expectedSeatbeltProfile (file://cli/test/launch-sandboxed-gates.test.mjs:469:11)
    async TestContext.<anonymous> (file://cli/test/launch-sandboxed-gates.test.mjs:1072:20)
```

**Reason.** This is a sandbox refusal (`operation not permitted` on a credential path), not a defect of the branch. The test helper `expectedSeatbeltProfile` in `cli/test/launch-sandboxed-gates.test.mjs` builds its credential `homes` list from both the fixture `HOME` and the account's real home (`passwdHome(f, { dscl: true })`), then, for each base-profile credential path that `existsSync` reports present, calls `realpathSync(q)` (the line `if (realpathSync(q) !== q) v.push(...)`). Under the run's sandbox the real `<home>/.ssh` is read-denied, so `existsSync` answers true but `realpathSync`'s `lstat` is refused with `EPERM`. The branch's only edit to this file (Task 1, commit `bab0d5bb`) changed the header comment and the post-collect wait in `(sb1)`; it did not touch `expectedSeatbeltProfile`, and the throw comes before any of the changed assertions are reached. Changing the test or the helper to step around the refused read is forbidden without an operator's authorisation (`layer-implementer.md` → **A sandbox refusal is the boundary working, in every mode.**).

**Operator's remedy.** Run gate 4 for this round where `<home>/.ssh` is readable — that is, outside the run's sandbox — or lift the refusal through the named opt-out: `sandbox.optOut` in `devscene.config.json` with its `reason`, followed by `init --upgrade`. (The other remedy that paragraph names, a `sandbox.allowedDomains[]` entry, covers network hosts and does not apply to a file read.) Or, if the test should not read the real home under any sandbox, authorise a fix on the branch in a park answer that names this test.

### (sb5) Seatbelt: a registered clone takes its protected paths from the recorded per-run profile, and refuses without one

Quoted from the log (gate 4, `npm test`):

```
not ok 739 - (sb5) Seatbelt: a registered clone takes its protected paths from the recorded per-run profile, and refuses without one
  location: 'cli/test/launch-sandboxed-gates.test.mjs:1119:1'
  error: "EPERM: operation not permitted, lstat '<home>/.ssh'"
  stack: |-
    realpathSync (node:fs:2791:29)
    expectedSeatbeltProfile (file://cli/test/launch-sandboxed-gates.test.mjs:469:11)
    async TestContext.<anonymous> (file://cli/test/launch-sandboxed-gates.test.mjs:1124:20)
```

**Reason.** Same refused read as `(sb1)`: `(sb5)` calls the same `expectedSeatbeltProfile` helper (`const expected = await expectedSeatbeltProfile(f, clone, profileFile, gateTmpdir(f));`), whose `realpathSync` on the real `<home>/.ssh` is refused by the run's sandbox. The branch did not change `(sb5)` or the helper. Changing code or the test to avoid the refusal is forbidden without authorisation.

**Operator's remedy.** The same as for `(sb1)`: run gate 4 outside the run's sandbox, or set `sandbox.optOut` with its `reason` in `devscene.config.json` and run `init --upgrade`; or authorise a fix on the branch in a park answer that names this test.

**Park answer.** The answer to Q1 chooses option 4 and authorises no change on the branch, so neither entry is converted. Quoted from `harness-runs/clarifications/chore_run_gates_round_end_best_effort/answer_1.md`: "accept (sb1) and (sb5) as known-environmental for this branch and continue to Phase D despite the failing gate" and "Do not change the tests or the helper on this branch." The answer says the failure predates this branch and is tracked in its own issue, "cli fix_seatbelt_tests_credential_lstat".

Park answer consumed: harness-runs/clarifications/chore_run_gates_round_end_best_effort/answer_1.md

## Source failures

There are no earlier-round logs, so every failure below is classed **new this round**.

- **typecheck gate** (`commands.typecheck`) — `exited 0`; no failure.
- **test gate** (`commands.test`) — `exited 1`, from `run-gates: 1 failed, 29 passed` / `- 4 npm test`:
  - `4 npm test (exit 1)` — `# fail 2`, wholly made up of the two tests below; no other failure in this gate.
    - `cli/test/launch-sandboxed-gates.test.mjs` — `not ok 735 - (sb1) a Seatbelt run is pending, collected by --wait, under the expected profile, with a private TMPDIR it removes` → `## Not fixable on this branch` (new this round).
    - `cli/test/launch-sandboxed-gates.test.mjs` — `not ok 739 - (sb5) Seatbelt: a registered clone takes its protected paths from the recorded per-run profile, and refuses without one` → `## Not fixable on this branch` (new this round).
  - `6a no machine paths` — `REPORT`, "report-only, never fails the round"; not a failure, no finding.
  - `13d` and `14d` — `SKIPPED`; not failures, no finding.

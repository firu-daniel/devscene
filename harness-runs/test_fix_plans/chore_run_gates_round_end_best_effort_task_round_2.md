# Test Fix Plan: chore_run_gates_round_end_best_effort — task round 2

## Context

**Branch:** `chore_run_gates_round_end_best_effort`
**Test log:** `harness-runs/test_run_logs/chore_run_gates_round_end_best_effort/task_round_2.log`
**Earlier logs:** `harness-runs/test_run_logs/chore_run_gates_round_end_best_effort/task_round_1.log`
**Summary:** The typecheck gate passed; the test gate ran only gate 4, focused on `test/launch-sandboxed-gates.test.mjs` (the file that failed in round 1), and the same two Seatbelt cases, (sb1) and (sb5), failed again with a sandbox read refusal on the credential directory `<home>/.ssh`, which is outside the tree and not fixable on this branch.

This round ran only part of the test gate. The log says so: `run-gates: stopped early: ran only gates 4 and test files test/launch-sandboxed-gates.test.mjs, which failed in task_round_1; every other gate and test file did not run, so this round cannot pass`. Only the results of that focused run are classified below; nothing round 1 ran and this round did not is read as fixed or as persisting.

---

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the per-item fix loop.** The orchestrator walks the `[ ]` entries below top-to-bottom; the commit step flips each one to `[x]` as that fix's commit lands. `[ ]` markers anywhere else (for example, sub-step bullets inside per-finding files) are informational only and are never the iteration source.

None. Every failure in this round's log is listed under `## Not fixable on this branch`.

---

## Must Fix

None.

---

## Not fixable on this branch

Both failures share one cause: the test helper `expectedSeatbeltProfile` in `cli/test/launch-sandboxed-gates.test.mjs` builds the expected Seatbelt profile by walking the base profile's `sandbox.credentials.files[]` paths and, for each one that `existsSync` reports present, calling `realpathSync(q)` — `if (realpathSync(q) !== q) v.push(...)`. The run's own sandbox denies reads of the credential directory `<home>/.ssh`, so `realpathSync`'s `lstat` is refused with `EPERM`. That is the sandbox-refusal signature (`Operation not permitted`) on a credential path the sandbox hides by design, not a defect in the tree: the refused line is unchanged by this branch (the branch's test edits, in commit `bab0d5bb`, touch the header comment, the (sb1) wait condition, the (w) cases and remove `alive`/`groupAlive`, not the credential walk at the helper's `realpathSync` call). The same two cases failed with the identical error in round 1's full run. No finding is planned that deletes, skips or weakens these cases, or changes the helper, to avoid the refusal.

**Operator's remedy** (per `layer-implementer.md` → **A sandbox refusal is the boundary working, in every mode.**): the refusal is a filesystem read of a credential path, not a network host, so no `sandbox.allowedDomains[]` entry applies; the remedy is the named opt-out `sandbox.optOut` with its `reason` in `devscene.config.json`, followed by `init --upgrade` — or run the Run gates round from a session whose sandbox does not hide `<home>/.ssh` — so that the gate run can `lstat` the credential paths the test's expected profile is built from.

- **(sb1) a Seatbelt run is pending, collected by --wait, under the expected profile, with a private TMPDIR it removes** — gate 4, `cli/test/launch-sandboxed-gates.test.mjs`.

  ```
  not ok 24 - (sb1) a Seatbelt run is pending, collected by --wait, under the expected profile, with a private TMPDIR it removes
    location: 'cli/test/launch-sandboxed-gates.test.mjs:1039:1'
    failureType: 'testCodeFailure'
    error: "EPERM: operation not permitted, lstat '<home>/.ssh'"
    code: 'EPERM'
    stack: |-
      realpathSync (node:fs:2791:29)
      expectedSeatbeltProfile (cli/test/launch-sandboxed-gates.test.mjs:469:11)
      async TestContext.<anonymous> (cli/test/launch-sandboxed-gates.test.mjs:1072:20)
  ```

  Reason: the run's sandbox refuses a read of `<home>/.ssh`; the cause lies outside the tree.

- **(sb5) Seatbelt: a registered clone takes its protected paths from the recorded per-run profile, and refuses without one** — gate 4, `cli/test/launch-sandboxed-gates.test.mjs`.

  ```
  not ok 28 - (sb5) Seatbelt: a registered clone takes its protected paths from the recorded per-run profile, and refuses without one
    location: 'cli/test/launch-sandboxed-gates.test.mjs:1119:1'
    failureType: 'testCodeFailure'
    error: "EPERM: operation not permitted, lstat '<home>/.ssh'"
    code: 'EPERM'
    stack: |-
      realpathSync (node:fs:2791:29)
      expectedSeatbeltProfile (cli/test/launch-sandboxed-gates.test.mjs:469:11)
      async TestContext.<anonymous> (cli/test/launch-sandboxed-gates.test.mjs:1124:20)
  ```

  Reason: the run's sandbox refuses a read of `<home>/.ssh`; the cause lies outside the tree.

**Park answer (Q1, option 1 — fixed out of band, re-run).** The answer chooses to re-run the gates for the next round with no code change on this branch, and says not to change the tests or the helper here: the fix landed on `dev` as "fix: seatbelt tests credential lstat" and `dev` has been merged into this branch (merge commit `b64fec87`). The current tree agrees: `expectedSeatbeltProfile` in `cli/test/launch-sandboxed-gates.test.mjs` now resolves each credential path through `canonicalAnyway(q)` rather than the `realpathSync` call the round-2 stack names, and round 2 ran before that merge. No entry is converted into a finding; both stay here, and the next gate round is the check.

Park answer consumed: harness-runs/clarifications/chore_run_gates_round_end_best_effort/answer_2.md

---

## Source failures

- **Gate typecheck** — exited 0; no failure.
- **Gate test** — exited 1 (`run-gates: 1 failed, 0 passed` / `- 4 npm test, focused on 1 file(s)`); its failures are the two below.
  - **Gate 4 — `npm test`, focused on `test/launch-sandboxed-gates.test.mjs`** (`FAIL  4 npm test, focused on 1 file(s) (exit 1, 107 s)`; `# pass 28`, `# fail 2`):
    - `(sb1) a Seatbelt run is pending, collected by --wait, under the expected profile, with a private TMPDIR it removes` → `## Not fixable on this branch`. **Persisting** (round 1: `not ok 735`, same error).
    - `(sb5) Seatbelt: a registered clone takes its protected paths from the recorded per-run profile, and refuses without one` → `## Not fixable on this branch`. **Persisting** (round 1: `not ok 739`, same error).

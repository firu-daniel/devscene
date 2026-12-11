### 1. F18 records its per-call messages only as expected output, though the reproduction it records prints them and they can now be quoted as captured

**File:** `docs/sandbox-verification.md` (`## 5. Failures and their follow-ups`, row `F18`): "*Not captured:* the per-call messages of the measurement above were not kept"

`.claude/context/conventions.md` → `## Documents of record` says a measured fact states what was measured, the command and **the exact message**, so that a later version that behaves differently can be detected. Row F18 records the command and the outcomes. It records the six per-call Node messages only as the reproduction's *expected* output, because neither the planning session nor the plan reviewer kept them. A prediction does not let a later reader tell a behaviour change apart from a wrong prediction.

This review ran the row's recorded reproduction, and every prediction held. The run used the same profile and the same bash and Node bodies, with `<dir>` a fresh directory under the system temp directory. It differed in two ways only: `node` was invoked by its absolute path, and the table's `\|\|` escaping was written as plain `||`. It ran on 2026-12-11 on macOS 15.7.4 with Node v22.23.2, through `bash scripts/scratch-run.sh harness-runs/scratch/branch_review_f18_repro.mjs`. That probe is not committed. Its output, with `<dir>` substituted back in, was:

```
<dir>/.ssh e-false
<dir>/.ssh d-false
<dir>/.netrc e-false
<dir>/.netrc d-false
<dir>/.ssh existsSync true
<dir>/.ssh statSync EPERM EPERM: operation not permitted, stat '<dir>/.ssh'
<dir>/.ssh lstatSync EPERM EPERM: operation not permitted, lstat '<dir>/.ssh'
<dir>/.ssh realpathSync EPERM EPERM: operation not permitted, lstat '<dir>/.ssh'
<dir>/.ssh realpathSync.native EPERM EPERM: operation not permitted, realpath '<dir>/.ssh'
<dir>/.netrc existsSync true
<dir>/.netrc statSync EPERM EPERM: operation not permitted, stat '<dir>/.netrc'
<dir>/.netrc lstatSync EPERM EPERM: operation not permitted, lstat '<dir>/.netrc'
<dir>/.netrc realpathSync EPERM EPERM: operation not permitted, lstat '<dir>/.netrc'
<dir>/.netrc realpathSync.native EPERM EPERM: operation not permitted, realpath '<dir>/.netrc'
```

The exit status was 0 and stderr was empty.

**Fix:** in row F18's first cell, replace the `*Not captured:*` sentence and the expected-output sentence that follows it. These run from "*Not captured:* the per-call messages of the measurement above were not kept" through "`realpathSync.native` → `realpath`." Write in their place:

> *Captured from the reproduction* (the branch review of `fix_seatbelt_tests_credential_lstat`, 2026-12-11, macOS 15.7.4, Node v22.23.2; the same profile and bodies, with `node` by its absolute path), for each of `<dir>/.ssh` and `<dir>/.netrc`: `statSync` → `EPERM: operation not permitted, stat '<path>'`; `lstatSync` → `EPERM: operation not permitted, lstat '<path>'`; `realpathSync` → `EPERM: operation not permitted, lstat '<path>'`; `realpathSync.native` → `EPERM: operation not permitted, realpath '<path>'`. Bash printed `e-false` and `d-false` for both, and Node printed `existsSync true`.

Keep the sentence that follows, "A later run that prints otherwise is the detectable difference.", unchanged. Change nothing else in the row. This edit runs no test.

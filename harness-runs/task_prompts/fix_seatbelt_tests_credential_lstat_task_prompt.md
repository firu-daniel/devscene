The Seatbelt tests of `cli/test/launch-sandboxed-gates.test.mjs` pass when the suite itself runs inside a Seatbelt Run gates round on macOS. Today `(sb1)` and `(sb5)` fail there on every branch.

## Why

Seen on `chore_run_gates_round_end_best_effort`, 2026-12-10, in the first Run gates round that ran under the macOS Seatbelt launcher. The type check and every other test passed. Two tests failed, both with `EPERM: operation not permitted, lstat '<home>/.ssh'`:

- `(sb1) a Seatbelt run is pending, collected by --wait, under the expected profile, with a private TMPDIR it removes`
- `(sb5) Seatbelt: a registered clone takes its protected paths from the recorded per-run profile, and refuses without one`

Both throw inside the test helper `expectedSeatbeltProfile`. To predict the deny rules the launcher writes, it walks the base profile's `.sandbox.credentials.files` (`~/.ssh`, `~/.aws`, `~/.config/gh`, `~/.gnupg`, `~/.netrc`, the shell startup files and the rest) under both the fixture `HOME` and the account's real home (`passwdHome(f, { dscl: true })`). For each path that `existsSync` reports present, it calls `realpathSync`. The gate round's own Seatbelt profile denies `file-read*` on exactly those paths, so the `lstat` is refused. No real Seatbelt profile is applied by these tests: a recording `sandbox-exec` stub captures the profile text, and the helper's prediction is compared with it line by line. The only real sandbox involved is the gate round's own, around the whole suite, and its refusal is correct.

The launcher already handles the same refusal. For each credential path, `launch-sandboxed-gates.sh` writes the literal-path deny when `[ -e "$p" ]` holds, then tries `hr_canonical_path_nogit "$p"` and, when that fails, skips the canonical rule (`c="$(hr_canonical_path_nogit "$p")" || continue`). The helper does not degrade the same way: its `realpathSync` throws, and the test errors out before it compares anything.

Nobody saw this when `feat: macos run gates sandbox` merged: that branch's own Run gates rounds ran `in-session`, because the main checkout's launcher was still the earlier one. The re-render after it is what put the suite under Seatbelt for the first time. The failure is not caused by any branch since, so every macOS run now fails round 1 on these two tests and parks to ask.

## Decided

- The fix is in the test, not the sandbox: no credential path is opened to the gate round, and no `sandbox.optOut`.
- **The helper degrades like the launcher** (owner decision, 2026-12-11): when a credential path's canonical form cannot be resolved, `expectedSeatbeltProfile` expects the literal-path deny rule alone and skips the canonical one, instead of throwing. Inside a gate round the tests then assert the profile the launcher actually writes there; outside it, the full profile, canonical rules included.
- The tests are kept, not dropped: they are the Seatbelt arm's only coverage of the written profile, the `pending`/`--wait` collection, the private `TMPDIR` and a clone's per-run profile.

## Leads

_Starting points, not requirements. The planning session decides what holds._

- **The helper.** `cli/test/launch-sandboxed-gates.test.mjs` → `expectedSeatbeltProfile`, the loop over `.sandbox.credentials.files` and the line `if (realpathSync(q) !== q) v.push(...)`. `existsSync` answered true while `realpathSync` was refused; check which call Seatbelt lets through, and whether other helpers (`expectedVector` on the bwrap arm, anything else calling `realpathSync` or `statSync` on a real-home path) have the same exposure.
- **What the launcher does with the same path.** `cli/templates/scripts/launch-sandboxed-gates.sh` (rendered to `scripts/`) → the credential loop that ends `c="$(hr_canonical_path_nogit "$p")" || continue`. Check that the helper's existence test and its resolve-or-skip step match the launcher's `[ -e ]` and `hr_canonical_path_nogit` on every outcome — present and resolvable, present and refused, absent — or the two predictions can still differ on some host. The helper's header comment ("then its canonical form where that differs") should say "where it can be resolved".
- **The real home at all (optional).** The helper adds the real home because the launcher reads it through `dscl`. Pointing the launcher's home lookup at a fixture home would keep the tests off the account's real credential paths. This is not required by the decision above; take it only if it is small.
- **Owed macOS checks.** `docs/sandbox-verification.md` §11 (SG1–SG6) are owed measurements for the Seatbelt arm. Check whether any of them covers a suite running inside the sandbox it tests, and record what this shows.

## Out of scope

- Changing the base profile's credential list or the Seatbelt rules the launcher writes, unless the launcher is found to write a wrong rule.
- The bwrap arm, except where a lead above shows the same exposure.

## Done when

- `(sb1)` and `(sb5)` pass in a Run gates round run under the macOS Seatbelt launcher, and still pass outside it.
- `expectedSeatbeltProfile` skips a canonical rule it cannot resolve, as the launcher does, and never throws on a refused credential path.
- The canonical-path deny rule is still asserted where it can be resolved.


### 1. `doctor`'s `profile-sandbox` consequence says only a bubblewrap host's Run gates refuse without the launcher's exclusion

**File:** `cli/src/doctor/checks.ts` (`SANDBOXED_WRAPPER_CONSEQUENCE`, and the doc comment directly above it) — "the gate launcher there cannot start its own `bwrap` sandbox on a bubblewrap host"; mirrored in `docs/cli.md` §7 → the bullet opening "**`profile-sandbox` is a warning without `--remote-job` and a failure under it**" — "the gate launcher there cannot start its own `bwrap` sandbox on a bubblewrap host, so Run gates refuse and an unattended run parks"

Before this branch, a macOS launcher answered `in-session` whatever its exclusion. So on macOS a profile that lacked the launcher's `sandbox.excludedCommands` entry cost Run gates nothing, and the consequence `doctor` prints was correct to name only the bubblewrap host. This branch changes that. On macOS with the sandbox on, the launcher now takes the Seatbelt arm (`cli/templates/scripts/launch-sandboxed-gates.sh` → THE CHECKS, check 5). If its call runs inside the session's own Seatbelt sandbox, as it does without the exclusion, its preflight `sandbox-exec -p '(version 1)(allow default)' /usr/bin/true` is expected to fail. That fails check 12, which refuses, and Phase G parks. The launcher header and `docs/sandbox-record.md` residual 13 → **Where it cannot run.** state this, derived from the code and owed as `docs/sandbox-verification.md` §11 `SG6`. `doctor`'s warning line (`` `<path>` lacks <entry>: without it … ``) still tells a macOS adopter that the gate consequence is a bubblewrap-host matter. The text gives no wrong step, so this is a Should Fix and not a Must Fix. It is still inaccurate output that the adopter acts on.

**Fix:** in all three places, replace the bubblewrap-only clause with the wording below. Leave the rest of each sentence unchanged.

- `cli/src/doctor/checks.ts` → `SANDBOXED_WRAPPER_CONSEQUENCE`: replace
  `the gate launcher there cannot start its own \`bwrap\` sandbox on a bubblewrap host, so Run gates refuse and an unattended run parks`
  with
  `the gate launcher there cannot start its own sandbox, \`bwrap\` on a bubblewrap host or \`sandbox-exec\` on macOS, so Run gates refuse and an unattended run parks`
- The doc comment above it: replace *"The gate launcher cannot start its own `bwrap` sandbox on a bubblewrap host, so Run gates refuse and an unattended run parks (`docs/sandbox-verification.md` F10)."* with *"The gate launcher cannot start its own sandbox, `bwrap` on a bubblewrap host (`docs/sandbox-verification.md` F10) or `sandbox-exec` on macOS (derived from the code, owed as `docs/sandbox-verification.md` §11 SG6), so Run gates refuse and an unattended run parks."*
- `docs/cli.md` §7, the `profile-sandbox` bullet: make the same replacement as in the constant, so the documentation keeps quoting the output it describes.

No test file quotes this wording (`grep -rn "cannot start its own" cli/test` is empty), so the fix edits no test and runs none of its own. The unit's type check covers the constant.

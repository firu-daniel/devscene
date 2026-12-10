### Task 7 — Record the Seatbelt arm in `docs/sandbox-record.md`

**Goal:** Bring `docs/sandbox-record.md` up to the launcher's macOS arm, everywhere it states what the launcher does on which host. That covers §2's excluded-entries paragraph and its **Why each.** bullet, residual 5's `PATH` trust, and residual 13, which today covers a bubblewrap host only.

**Depends on:** Task 2, whose arm this records, and Task 6, whose rows `SG1`–`SG6` in `docs/sandbox-verification.md` §11 this file cites as owed. What Task 2 ships, restated:
- **Host dispatch.** With the base profile's sandbox on, the launcher runs the target's `run-test-suite.sh --no-detach <label>` under `bwrap` on Linux and WSL2, and under a Seatbelt profile through `sandbox-exec` on macOS. With `.sandbox.enabled` `false` it answers `in-session` on every host. A host with neither refuses.
- **What the Seatbelt profile holds.** Writes only to the target and a private temp directory (`TMPDIR`). Writes denied to every exact `denyWrite` path under the target, the ten built-in root paths, `.claude` and `.git`. Reads denied to the base profile's credential paths, under `HOME` and the passwd home. Credential `envVars` and `RUN_TEST_SUITE_WORKER` unset. All network denied but loopback. Name resolution, Apple Events and the Launch Services lookups denied.
- **What it does not hold.** No placeholder is planted, so there is nothing to sweep. There is no `--die-with-parent`, so the round ends through `TERM` to the supervisor's process group. Loopback is the host's own, so the worker can reach a host loopback service, as the macOS session can (`docs/sandbox-verification.md` §5 F8), where the `bwrap` worker cannot. A gate that writes `/tmp` by literal path fails, because only its private `TMPDIR` is writable. A `denyWrite` entry carrying `*` is not applied.
- **Where it cannot run.** Without `sandbox-exec` on `PATH`, or with its preflight failing — which covers a launcher issued inside the session's own sandbox — it refuses. Phase G escalates the refusal, so an unattended run parks.
- **The environment.** `PATH` also finds `sandbox-exec` and `dscl`.

**Story-wide constraints this task acts on.** Every statement about the Seatbelt arm is **derived from the code**, and says so, until §11's rows are taken by hand. No figure is recorded. `sandbox-exec` is deprecated in its man page but present on macOS 15.7.4, and Claude Code's own sandbox runtime applies its profiles through it. State both, and that a host where it no longer starts gets the refusal, never an unsandboxed run.

### Targets

- `docs/sandbox-record.md` — §2's paragraph after the excluded-entries block, its **Why each.** `launch-sandboxed-gates.sh` bullet, §6 residual 5 and residual 13.

**Work:**

- [ ] §2: replace *"Off a bubblewrap host the launcher answers `in-session` and starts nothing (… check 4)."* with the three answers above. Cite the launcher's THE CHECKS by its new check numbers (check 4 for the base profile, check 5 for the host).
- [ ] §2 **Why each.**, the `launch-sandboxed-gates.sh` bullet: add the macOS reason. On macOS the excluded call keeps `sandbox-exec` out of the session's own Seatbelt sandbox, where a second profile is expected to fail (derived, owed as `SG6`). Name THE SEATBELT PROFILE beside THE BWRAP VECTOR as what the launcher runs the target's gates in.
- [ ] Residual 5: add `sandbox-exec` and `dscl` to what `PATH` chooses for the gate launcher, beside `bwrap` and `setsid`.
- [ ] Residual 13: retitle it *"On a bubblewrap host and on macOS the gate run is sandboxed by the launcher, not by Claude Code."*. Keep its number, by which other files cite it. Keep every existing bullet. Under **What that sandbox holds**, add a **On macOS** sub-list (the Seatbelt holds above). Under **What it does not hold**, add the Seatbelt items above. Under **Where it cannot run**, add the `sandbox-exec` refusals and the deprecation sentence. Under **What is owed**, cite `docs/sandbox-verification.md` §11 rows `SG1`–`SG6`, all owed.

**Verification:**

- `git grep -n -i "off a bubblewrap host" -- docs/sandbox-record.md` no longer finds §2's `in-session` sentence.
- Residual 13's heading keeps the number 13, and `git grep -n "residual 13" -- docs cli plugin` finds every citer still pointing at a residual that covers the launcher's sandbox.
- Every new Seatbelt statement carries *derived from the code* or names its §11 row, and none is graded `pass` or `fail`.

**Deviations from plan:**
- The deprecation sentence (`sandbox-exec`'s man page marks it deprecated; present on macOS 15.7.4; Claude Code's sandbox runtime applies its profiles through it) is the story's statement, not re-read here: `sw_vers; command -v sandbox-exec; man sandbox-exec | … grep -i deprecat` was refused (*"Permission to use Bash has been denied because Claude Code is running in don't ask mode"*). The record marks it *"neither re-read for this record"*; the evidence it rests on is the story plan's constraint line.
- **Assumption:** §2's `expectedSandbox` citation kept, attached to *"All four entries are written on every host"*, which is what that function derives; the launcher's three answers cite THE CHECKS checks 4 and 5 alone. Reversible by moving the citation.
- **Assumption:** residual 13's **Where it cannot run.** also cites THE CHECKS checks 11 and 12 (binary on `PATH`, preflight), the launcher's own numbering for the `sandbox-exec` refusals. Reversible.

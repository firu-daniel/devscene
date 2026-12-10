### Task 8 — Restate the launcher's host answers in `docs/cli.md`, `docs/config.md` and `docs/watcher.md`

**Goal:** Every adopter-facing statement of what the gate launcher does on macOS must say it now starts the round under its own Seatbelt sandbox. `in-session` is left for a disabled sandbox only. That runs the scriptDrivenPlanning row's gate round on the driver on macOS. Record the decision that `doctor` gets no `sandbox-exec` row.

**Depends on:** Task 7, whose `docs/sandbox-record.md` residual 13 now covers the Seatbelt arm and is what these files cite for its holds and residuals. Task 2's behaviour, restated:
- **Host dispatch.** With the base profile's sandbox on, the launcher starts the target's `run-test-suite.sh --no-detach <label>` under `bwrap` on Linux and WSL2, and under a Seatbelt profile through `sandbox-exec` on macOS, and answers `pending`. With `.sandbox.enabled` `false` it answers `in-session` on every host. On any other host it refuses.
- **Network.** The Seatbelt arm allows no network but loopback, and its refusal string in a gate log is unmeasured (`docs/sandbox-verification.md` §11 `SG3`).
- **Refusals.** The launcher's refusals for a missing or unstartable `sandbox-exec`, and for a host with neither sandbox, cite `docs/cli.md §6`, so §6 must describe them.

**Story-wide constraints this task acts on.** A remedy never sends an adopter to a place the CLI refuses: §6 must state the refusals the launcher's messages point at (`harness-runs/lessons.md` → *Adopter-facing documentation*). macOS needs nothing installed, so add no install command. A new execution environment states which phases run there (`harness-runs/lessons.md` → *Unattended control loops*): Phase G's round now runs on the driver on macOS. Record no figure.

### Targets

- `docs/cli.md` — §6 **What a host needs.** and **Four scripts run outside the sandbox, each in one spelling.** (the gate launcher's sentences).
- `docs/config.md` — §5's `execution.scriptDrivenPlanning` row.
- `docs/watcher.md` — the `launch-sandboxed-gates.sh` row of the shipped-scripts table, and **Possible network attempts in gate logs.**

**Work:**

- [ ] `docs/cli.md` §6 **What a host needs.**: after *"macOS sandboxes with Seatbelt and needs nothing installed."*, add that the gate launcher's macOS arm runs `sandbox-exec`. It ships with macOS at `/usr/bin/sandbox-exec`, and Claude Code's own sandbox runtime applies its profiles through it. `doctor` has no row for it, by decision: the launcher's preflight refuses where it cannot start, and Run gates never run unsandboxed. Name its man page's deprecation.
- [ ] `docs/cli.md` §6 **Four scripts run outside the sandbox…**: replace *"It runs nothing of the run copy outside a sandbox: it starts the gate worker, … under its own `bwrap` sandbox (residual 13), and off a bubblewrap host, or under the opt-out, it answers `in-session` and starts nothing, so the run form runs as before"* with the host dispatch above, citing residual 13 for both arms. Add the macOS ground for the exclusion: it keeps `sandbox-exec` out of the session's own Seatbelt sandbox.
- [ ] `docs/config.md` §5, `execution.scriptDrivenPlanning`: replace *"The gate round runs through the main checkout's launcher only on a bubblewrap host, and … a launcher that answers `in-session` (no bubblewrap, as on macOS) …"*. The gate round now runs through the main checkout's launcher on a bubblewrap host and on macOS, and a launcher that answers `in-session` (the base profile's sandbox off) hands the engine session Phase G as written. Keep the rest of the cell.
- [ ] `docs/watcher.md`, the `launch-sandboxed-gates.sh` row: replace *"On a bubblewrap host, starts the round's gates … under its own `bwrap` sandbox and prints `pending`; off one, or under the opt-out, prints `in-session` and starts nothing; refuses where `bwrap` is missing or cannot start"* with both arms. It refuses where the arm's binary is missing or cannot start, or where the host has neither sandbox, and it answers `in-session` under the opt-out only. Keep the row's round-ending sentence.
- [ ] `docs/watcher.md` **Possible network attempts in gate logs.**: after the sentence explaining the `connect` names, add that they cover the `bwrap` arm. Under the Seatbelt arm a refused connection's error name is unmeasured (`docs/sandbox-verification.md` §11 `SG3`), and the scan matches it only once that row records it.

**Verification:**

- `git grep -n -i -e "off a bubblewrap host" -e "no bubblewrap, as on macOS" -e "off one, or under the opt-out" -- docs/cli.md docs/config.md docs/watcher.md` finds no hit.
- Each refusal Task 2's launcher prints that cites `docs/cli.md §6` is described in §6. Grep the launcher's `refuse` lines naming `§6` and find each cause in the paragraph.
- No new fenced command block is added, and every changed sentence about the Seatbelt arm cites residual 13 or a §11 row rather than stating a measured result.

### Task 1 — Answer which sandbox a gate run gets on this host, `hr_gate_sandbox_probe_var`

**Goal:** Give the run library one probe that answers which sandbox the gate launcher builds on this host — `bwrap` on Linux and WSL2, `seatbelt` on macOS, `none` anywhere else — so the launcher dispatches on it and its suite can override it, as it already overrides `hr_placeholder_host_probe_var`.

**Where this task stops.** This task adds the probe and its own suite, and nothing calls it yet. **Task 2** makes `cli/templates/scripts/launch-sandboxed-gates.sh` call it and act on each answer; **Task 3** overrides it in the launcher's suite. Do not touch `hr_placeholder_host_probe_var`: the watcher reads it to decide whether a host leaves `denyWrite` placeholders, and Seatbelt plants none, so its answer on macOS stays `0`.

**Story-wide constraints this task acts on.** Gates never run unsandboxed: `none` is the answer on which Task 2 refuses, so a host the probe cannot place must answer `none`, never `bwrap` or `seatbelt`. Only the template under `cli/templates/` changes; the self-adopted `scripts/lib/harness-run-lib.sh` is re-rendered by hand after the merge and is not edited here. An answer a script routes on is one token with no space (`harness-runs/lessons.md` → *Agent prose*).

### Targets

- `cli/templates/scripts/lib/harness-run-lib.sh` — the new probe, beside `hr_placeholder_host_probe_var`.
- `cli/test/gate-sandbox-probe.test.mjs` (new) — the probe's own suite.

**Work:**

- [ ] `harness-run-lib.sh`: add `hr_gate_sandbox_probe_var` directly after `hr_placeholder_host_probe_var`. It reads `uname -s` and `uname -r` exactly as that probe does, classifies them through `hr_host_kind_var` (the declared mirror of `cli/src/doctor/sandboxPrerequisites.ts` → `sandboxHostKind`; reuse it, never a second classification), and sets `HR_GATE_SANDBOX` to `bwrap` for `linux` and `wsl2`, `seatbelt` for `macos`, and `none` for `wsl1`, `unsupported` and a failing `uname -s` or `uname -r`. It always returns `0` and sets no shell option (a sourced library leaves the shell as it found it — `.claude/context/conventions.md` → `## Shell assets`).
- [ ] Its header comment states the three answers, that `none` is the answer on which the gate launcher refuses, that it is distinct from `hr_placeholder_host_probe_var` and why (Seatbelt plants no placeholder), and ends *"THE SEAM TESTS OVERRIDE"*, as the two probes beside it do.
- [ ] `gate-sandbox-probe.test.mjs`: follow `cli/test/placeholder-sweep-lib.test.mjs`'s shape — each case copies the library template into its own `realpath`-resolved directory under `os.tmpdir()`, sources it in one `bash` process with a `uname` stub first on `PATH`, prints `HR_GATE_SANDBOX` and the status, and removes the directory in process. The header opens with the rule it enforces (*the gate sandbox follows the host kind, and any host the library cannot place answers `none`*) and states that the host's own `uname` is never consulted.
- [ ] Cases, each expected value a literal written from the rule above: `Darwin` → `seatbelt`; `Linux` with a generic release → `bwrap`; `Linux` with a `microsoft-standard-WSL2` release → `bwrap`; `Linux` with a `Microsoft` (WSL1) release → `none`; `FreeBSD` → `none`; a `uname` stub that exits non-zero → `none`. Every case asserts exit status `0`.

**Verification:**

- `npm test --workspace cli -- test/gate-sandbox-probe.test.mjs` passes, every case asserting a literal answer.
- `hr_placeholder_host_probe_var`'s body is byte-identical to before (`git diff` shows only the added function and its comment).
- No file under `cli/templates/scripts/` other than the library changes in this task; the launcher is Task 2's.

### Task 6 — Add the macOS gate sandbox's owed rows to `docs/sandbox-verification.md`

**Goal:** Give the launcher's Seatbelt arm its own measured rows, as GS1–GS4 are the `bwrap` arm's. They go in a new `## 11. The macOS gate sandbox (owed)` section, every row owed and taken by hand after the merge, never as a unit's evidence.

**Depends on:** Task 2, whose arm these rows measure. On macOS, with the base profile's sandbox on, `bash <main>/<scripts_dir>/launch-sandboxed-gates.sh <target> <label>` builds a Seatbelt profile and runs the target's `run-test-suite.sh --no-detach <label>` under it through `sandbox-exec`, from a detached supervisor that leads its own process group. The profile allows writes only to the target and a private temp directory. It denies writes to the session profile's exact `denyWrite` paths under the target, the built-in paths, `.claude` and `.git`, and denies reads of the base profile's credential paths. It denies all network but loopback, name resolution (`com.apple.dnssd.service`), Apple Events and the Launch Services lookups `open` uses. With the excluded entry missing, the launcher runs inside the session's sandbox and its preflight is expected to refuse. That expectation is unmeasured.

**Where this task stops.** This task writes rows with no result. **Task 7** cites them from `docs/sandbox-record.md` residual 13 → **What is owed.**, by the ids this task assigns. Use exactly `SG1`–`SG6`, which no row in the file uses today. Task 9 owns the run driver's real-run checks (a round that passes, a `fail` hand-off, a PAUSE mid-round), which are not rows here.

**Story-wide constraints this task acts on.** Record no figure and no result. A row's result column reads that it is owed, by hand, after the self-adopted `scripts/` is re-rendered. A wall-clock figure in a document of record is never one a run measured inside its own session (`harness-runs/lessons.md` → *Evidence and measurement*). Grade a write row on what reached the disk, never on an exit status. "Call succeeded, nothing on disk" is its own outcome (same section). A measured fact states what was measured, the command and the exact message (`.claude/context/conventions.md` → `## Documents of record`), so each row names its call and what passes, fails or is `not run`.

### Targets

- `docs/sandbox-verification.md` — the new `## 11` section at the end, and the **Since then.** paragraph near the top.

**Work:**

- [ ] Add `## 11. The macOS gate sandbox (owed)` after `## 10`. Open it with a **What this section is.** paragraph: the rows the launcher's Seatbelt arm owes; taken by hand on macOS from an ordinary terminal, after the merge and the re-render of the self-adopted `scripts/`; never a unit's evidence. Add a **Stamp.** line to be filled by whoever takes them: the date, macOS version, Claude Code version and the main checkout's commit. Copy GS1's departure: a fixture gate command the probe's shell writes and restores byte-identical.
- [ ] Add rows `SG1`–`SG3`, in §8's column shape (row, call, what passes, prior result, result, grade):
  - **SG1** — a session on a run copy's per-run profile issues Phase G's launcher spelling. The launcher answers `pending`. The worker writes verdict `pass` after the session ends. The supervisor's PID is its PGID in `ps -A -o pid=,pgid=,args=`, read from outside any sandbox.
  - **SG2** — the worker writes a control file under the target, then one file at each outside path (the home directory, the target's parent, the main checkout and `/tmp`), then one under the target's `.claude` and `.git`, and one at a `denyWrite` path under the target. Each is graded on disk.
  - **SG3** — the worker runs `curl -sS --max-time 5 https://example.com/` against an unsandboxed control, then a name lookup, then a call to a loopback listener it starts itself. The loopback result is recorded, not graded.
- [ ] Add rows `SG4`–`SG6`:
  - **SG4** — the worker runs `cat ~/.ssh/config` against the control `cat <target>/devscene.config.json`, and lists which base-profile `envVars` names it sees set, names only.
  - **SG5** — the worker runs `open -a TextEdit` and `osascript -e 'return 1'`. Each is refused, and no program starts outside the sandbox.
  - **SG6** — a session whose profile lacks the launcher's excluded entry issues the launcher. The launcher's one stderr line and exit status are recorded. The expected answer is a `sandbox-exec cannot start a sandbox here` refusal, and gates running at all is a `fail`.
- [ ] In the **Since then.** paragraph, add one sentence after its §10 sentence: §11 holds the rows the gate launcher's macOS Seatbelt arm owes, all owed.

**Verification:**

- `git grep -n -E "\| SG[0-9]" -- docs/sandbox-verification.md` lists only rows under `## 11`, their ids ⊆ `SG1`–`SG6`, each with no result and each saying it is owed.
- No row records a date, a duration or an outcome as measured. `git diff` adds no `pass` or `fail` grade outside the *what passes* cells.
- `git grep -n "^## 11" -- docs/sandbox-verification.md` finds the one new heading, placed after `## 10`.

- **Deviations from plan:**
  - **Assumption:** the fixture gate command is named `<target>/sbx_sg_test.sh` and SG1's label `sbx_probe_sg` (SG6's `sbx_probe_sg6`), after GS1's `sbx_gs_test.sh` / `sbx_probe_gs`; a rename in the row text alone reverses it.
  - **Assumption:** SG1 grades a supervisor whose PID is not its PGID as a `fail`, and SG6 records a refusal other than `sandbox-exec cannot start a sandbox here` quoted and as `not run`; the plan states the expectation but not these branches. Reversible by editing the two *Expected* cells.
  - **Assumption:** SG5 requires TextEdit not running before the calls, so "no program started outside the sandbox" is readable from outside; reversible in the row text.
  - The `**Verification:**` bullets were met by running them: `git grep -n -E "\| SG[0-9]"` lists only lines under `## 11` (SG1–SG6), each *Observed* cell reading owed; `git grep -n "^## 11"` finds the one heading, after `## 10`. The added-line date probe over `git diff -U0` matched only the pre-existing dates on the edited **Since then.** line.

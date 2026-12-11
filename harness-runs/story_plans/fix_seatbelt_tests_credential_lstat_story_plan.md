# Story: Seatbelt tests survive a credential path the gate round refuses

## Context

On macOS the Run gates round now runs the whole suite under the Seatbelt launcher, and that round's own profile denies `file-read*` on the base profile's credential paths under the account's real home. `cli/test/launch-sandboxed-gates.test.mjs` → `expectedSeatbeltProfile` predicts the profile the launcher writes by walking those same real-home paths, and its `realpathSync` throws `EPERM … lstat '<home>/.ssh'`, so `(sb1)` and `(sb5)` fail every macOS round. The owner decided the fix goes in the test, not the sandbox. No credential path is opened, there is no `sandbox.optOut`, and the launcher's rules are unchanged. The helper degrades as the launcher does.

The planning session measured one fact the task prompt did not have. On this host (macOS 15.7.4, Node v22.23.2, `/bin/bash` 3.2.57), inside `sandbox-exec` with `(deny file-read* (subpath …))` on a directory and on a file, bash's `[ -e ]` and `[ -d ]` answer false for both, and Node's `existsSync` answers true. `statSync`, `lstatSync`, `realpathSync` and `realpathSync.native` all throw `EPERM`. So inside a gate round, the launcher's `[ -e "$p" ]` drops a refused credential path entirely and writes no literal rule either. A helper that keeps `existsSync` and only skips the canonical rule would still expect one literal rule the launcher never writes, and `(sb1)`/`(sb5)` would still fail. The plan therefore mirrors the launcher on every outcome. The existence test is what `[ -e ]` answers: `stat(2)` succeeds. The canonical step is what `hr_canonical_path_nogit` answers, with the rule skipped where that function fails. This keeps the owner's decision, which is to skip a canonical rule it cannot resolve as the launcher does and never throw, and it is the match the task prompt's second lead asks for.

The bwrap arm is left as it stands. Its helper reads no real home on macOS, where `getent` does not exist, and on Linux bubblewrap masks a credential path instead of refusing it. The plan records that finding but changes nothing there.

The work is two tasks: the `cli` test change, then the `general` record in `docs/sandbox-verification.md`. The in-sandbox half of the done-when is shown by this branch's own Run gates round on macOS. No unit produces that evidence.

**Top risks:** The likeliest failure is a helper that follows the owner-decision sentence literally ("the literal-path deny rule alone") and keeps `existsSync`. It passes outside the sandbox and still fails inside it. Task 1 guards against this by stating the measured `[ -e ]` divergence and requiring a `stat`-based existence test. The second risk is the new mode-`000` case breaking its own teardown, or passing vacuously as root. Task 1 restores the mode in a `finally` and skips under uid 0. The third is a document of record that states an unmeasured fact. Task 2 records the planning session's command and output verbatim and claims nothing about the gate round beyond what that round shows.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker** to `[x]`. In every flow that runs the unit loop, that role is the commit step, `commit-on-branch.sh --unit`. In the supervised flow, which runs no unit loop, it is the orchestrator itself. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/fix_seatbelt_tests_credential_lstat/task_<K>_plan.md`. The entries are in bottom-up ship order, with the catch-all layer last.

1. [x] **Task 1** — Make `expectedSeatbeltProfile` predict the launcher's credential rules on every outcome, and add case `(sb6)` _(layer: cli)_ _(points: 15)_
2. [x] **Task 2** — Record the Seatbelt credential-lstat failure as §5 F18 and what §11 SG1–SG6 do not cover _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"`docs/sandbox-verification.md` §11 (SG1–SG6) are owed measurements for the Seatbelt arm. Check whether any of them covers a suite running inside the sandbox it tests, and record what this shows."*

**Derivation entry — corpus files (command).** Re-run verbatim from the checkout root: `LC_ALL=C git grep -noE 'expectedSeatbeltProfile|launch-sandboxed-gates\.test\.mjs|\(sb[0-9]+\)|SG[1-6]([^0-9]|$)' -- '*.md' ':!harness-runs/**'`. It lists every Markdown line outside the run-artifact tree that names the helper, the suite, a Seatbelt case id or an SG row. Executed by the plan writer before shipping.

**Derivation entry — standing-artifact rows (procedure).**
- **First step, runnable:** `grep -nE 'sandbox-verification|launch-sandboxed-gates|Seatbelt|credential' harness-runs/README.md harness-runs/lessons.md harness-runs/improvement_suggestions.md`.
- **Artifact:** the three standing files at the top of `harness-runs/`.
- **Traversal:** each file in the order named, line by line.
- **Decision rule:** a line is reached when it states something about the Seatbelt arm's test helper, the gate launcher's credential rules, or `docs/sandbox-verification.md`'s rows that this branch's work changes.

**Closure invariant:** every site either entry reaches appears as a row below. Hits are grouped by file and section, and line numbers are hints, valid at plan time.

| # | Site (path + symbol or quoted anchor, or standing-artifact row id) | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `docs/sandbox-verification.md` → `## 5. Failures and their follow-ups` table (rows F12, F15, F17 name `cli/test/launch-sandboxed-gates.test.mjs`; lines 543, 546, 548) | — | command entry, `launch-sandboxed-gates.test.mjs` | `change` | Task 2 adds row F18 after F17; F12, F15 and F17 stay unchanged |
| 2 | `docs/sandbox-verification.md` → `## 11. The macOS gate sandbox (owed)` → **Departure, as GS1's.** and rows SG1–SG6 (lines 1126, 1130–1135) | — | command entry, `SG1`…`SG6` | `change` | Task 2 adds the coverage paragraph after the table. The rows themselves stay owed and unedited |
| 3 | `docs/sandbox-verification.md` → **Since then.** paragraph (line 17, "§11 holds the rows … SG1–SG6, all owed") | — | command entry, `SG1`, `SG6` | `change` | Task 2 adds one sentence naming F18 |
| 4 | `docs/cli.md` lines 462 and 528 (the `SG6` / `SG1` citations about the launcher's preflight and the four out-of-sandbox scripts) | — | command entry, `SG1`, `SG6` | `no-change` | They state the launcher's behaviour and its owed rows, and this branch changes neither |
| 5 | `docs/flow-graph-walker.md` lines 645 and 647 ("held by … `cli/test/launch-sandboxed-gates.test.mjs`, with the launcher and the agent runner stubbed") | — | command entry, `SG1`, `SG6`, `launch-sandboxed-gates.test.mjs` | `no-change` | Still true. The suite still stubs `sandbox-exec`, and no row there describes the helper |
| 6 | `docs/sandbox-record.md` lines 32, 38 and 283–305 (the macOS launcher's Seatbelt profile: "reads denied to the base profile's `sandbox.credentials.files` …") | — | command entry, `SG1`–`SG6` | `no-change` | They describe the rules the launcher writes, which this branch leaves unchanged (task prompt, Out of scope) |
| 7 | `docs/watcher.md` line 271 (**Possible network attempts in gate logs.**, cites `SG3`) | — | command entry, `SG3` | `no-change` | About network-attempt scanning, which this branch does not touch |
| 8 | `harness-runs/README.md` line 9 ("the notification credentials …") | — | procedure entry, `credential`. Not reached | `no-change` | Names machine-local notification credentials, not the sandbox's credential paths |
| 9 | `harness-runs/lessons.md` line 99 (*"Refuse what an unattended run must never do in every execution mode …"*) | — | procedure entry, `credential`. Not reached | `no-change` | A trust-check rule about execution modes; this branch adds no refusal |

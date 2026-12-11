### Task 2 — Record the Seatbelt credential-lstat failure as §5 F18 and what §11 SG1–SG6 do not cover

**Goal:** Write three things into `docs/sandbox-verification.md`, the document of record for sandbox measurements:
- why every macOS Run gates round failed `(sb1)` and `(sb5)`;
- what was measured about it, and what fixed it;
- the answer to the task prompt's last lead: none of §11's owed rows SG1–SG6 covers a test suite running inside the sandbox it tests.

**Depends on:** Task 1, which changes `cli/test/launch-sandboxed-gates.test.mjs` as follows:
- `expectedSeatbeltProfile` decides a credential path's presence as bash's `[ -e ]` does (`stat(2)` succeeds; any error is absent) and no longer with `existsSync`.
- It takes the canonical form from `canonicalAnyway`, which now mirrors `hr_canonical_path_nogit` and returns `null` where that function returns 1. Where the result is `null`, the helper skips the canonical rule.
- It adds the case titled exactly `(sb6) Seatbelt: a credential path whose canonical form cannot be resolved gets its literal deny alone, and one that can gets both`.

This task cites those names and that title verbatim and changes nothing in the test file. The launcher and its library are unchanged by the branch.

**What binds this task** (`.claude/context/conventions.md` → `## Documents of record`):
- A measured fact states what was measured, the command and the exact message.
- A row's figures come from runs taken by hand or recorded in the task prompt, never from a unit's own run.
- This task adds no `Observed` cell to any SG row and changes no row's verdict.
- It states nothing about the Run gates round's outcome on this branch, which no unit has seen.

### Targets

- `docs/sandbox-verification.md` — **Since then.** (opening section), `## 5. Failures and their follow-ups` (new row F18 after F17), and `## 11. The macOS gate sandbox (owed)` (one paragraph after the table).

**Work:**

- [ ] **§5, row F18**, appended after F17 in the `| # | Failure | Rows | Follow-up |` table. Write it in the F12/F13 shape: a cell that leads with the failing case, then the cause, then a **Fixed by** follow-up.
  - **Failure cell.**
    - First, the failing cases: on macOS, inside a Run gates round run under the Seatbelt launcher, `cli/test/launch-sandboxed-gates.test.mjs` → `(sb1) a Seatbelt run is pending, collected by --wait, under the expected profile, with a private TMPDIR it removes` and `(sb5) Seatbelt: a registered clone takes its protected paths from the recorded per-run profile, and refuses without one` both fail with `EPERM: operation not permitted, lstat '<home>/.ssh'`.
    - Then where it was seen: on `chore_run_gates_round_end_best_effort`, 2026-12-10, in the first Run gates round under the Seatbelt launcher. The type check and every other test passed. The task prompt records this, and no figure was kept.
    - The cause: the helper `expectedSeatbeltProfile` walks the base profile's `.sandbox.credentials.files` under the real home too, and the round's own profile denies `file-read*` there.
    - Why it went unseen: `feat_macos_run_gates_sandbox`'s own rounds ran `in-session`, and the re-render after it put the suite under Seatbelt for the first time.
    - Close with "A test assumption, not a sandbox defect: the round's refusal is correct."
  - **Measured, in the same cell.** Write it in four parts, in this order, keeping `<dir>` as the placeholder for the scratch directory:
    1. **What was measured, and where.** The planning session of `fix_seatbelt_tests_credential_lstat` measured it on 2026-12-11 (macOS 15.7.4, Node v22.23.2, GNU bash 3.2.57), with `<dir>/.ssh` a directory and `<dir>/.netrc` a regular file, both denied `file-read*` by the profile. The round-0 plan reviewer re-measured the same outcomes on the same host with an equivalent command.
    2. **The command, stated as a reproduction.** Say in the cell that the planning session's exact invocation was not kept, and that the command below is the reproduction this row records — re-run it to re-measure. Setup: `mkdir -p <dir>/.ssh && : > <dir>/.netrc`. Then, as one line:

       ```
       sandbox-exec -p '(version 1)(allow default)(deny file-read* (subpath "<dir>/.ssh") (subpath "<dir>/.netrc"))' /bin/bash -c 'for p in <dir>/.ssh <dir>/.netrc; do [ -e "$p" ] && echo "$p e-true" || echo "$p e-false"; [ -d "$p" ] && echo "$p d-true" || echo "$p d-false"; done; node -e "const fs = require(\"fs\"); for (const p of process.argv.slice(1)) { console.log(p, \"existsSync\", fs.existsSync(p)); for (const [n, f] of [[\"statSync\", fs.statSync], [\"lstatSync\", fs.lstatSync], [\"realpathSync\", fs.realpathSync], [\"realpathSync.native\", fs.realpathSync.native]]) { try { f(p); console.log(p, n, \"ok\"); } catch (e) { console.log(p, n, e.code, e.message); } } }" <dir>/.ssh <dir>/.netrc'
       ```

       In the table cell, where a fenced block cannot sit, write the command inline in one code span, with each `|` it contains escaped as `\|` (the `||` of the two tests) so the row stays one row.
    3. **The outcomes measured.** For both paths: bash printed `e-false` and `d-false`; Node printed `existsSync true`; `fs.statSync`, `fs.lstatSync`, `fs.realpathSync` and `fs.realpathSync.native` each threw code `EPERM`.
    4. **The messages, split by provenance — do not merge the two.**
       - **Captured from a run:** `EPERM: operation not permitted, lstat '<home>/.ssh'`, the message the Run gates round printed for `realpathSync` (task prompt, `## Why`). Quote it verbatim.
       - **Not captured:** the per-call messages of the measurement above were not kept, by the planning session or by the reviewer's re-measurement. State that in the cell, and state what the reproduction prints for each in Node's `fs` error format, `EPERM: operation not permitted, <syscall> '<path>'`, labelled as the expected output of the reproduction and not as an observation: `statSync` → `stat`, `lstatSync` → `lstat`, `realpathSync` → `lstat` (it walks the path with `lstat`, as the captured message shows), `realpathSync.native` → `realpath`. A later run that prints otherwise is the detectable difference `## Documents of record` asks for.

    Then close the cell's measurement with: so inside such a round the launcher's `[ -e "$p" ]` drops a refused credential path, and writes no rule for it, while the old helper both expected one and threw resolving it.
  - **Rows cell:** `none: no SG row covers it (§11)`.
  - **Follow-up cell.**
    - Open with `**Fixed by `fix_seatbelt_tests_credential_lstat`.**` and state that the fix is in the test, not the sandbox: no credential path is opened and there is no `sandbox.optOut`.
    - Then what changed: the helper decides presence as `[ -e ]` does and resolves the canonical form as `hr_canonical_path_nogit` does, skipping a canonical rule it cannot resolve, as the launcher's `|| continue` does. It never throws on a refused path.
    - Covered by the case `(sb6)`, cited by its exact title, which runs outside any sandbox. The refused-path outcome itself needs a real Seatbelt profile, which no case applies.
    - **Observation, not changed here:** the bwrap arm's `expectedVector` → `mask` would throw on a refused `stat` too. No host reaches it: on macOS `getent` does not exist, so only the fixture home is read, and on Linux bubblewrap masks a credential path instead of refusing it.
    - End with "**Confirmation owed:** `(sb1)` and `(sb5)` passing in a macOS Run gates round under the Seatbelt launcher, recorded here from that round's log when one shows it."
- [ ] **§11, one paragraph after the SG table**, headed `**What these rows do not cover.**`. State the following:
  - SG1–SG6 run the launcher on a stub gate command (`bash <target>/sbx_sg_test.sh`, **Departure, as GS1's.**), so none of them runs a test suite inside the sandbox it tests.
  - The one such run seen so far is this repository's own suite in a Run gates round, which is how §5 F18 was found.
  - The suite stubs `sandbox-exec` and applies no real profile, so it cannot stand in for any SG row. Its own predictions must tolerate the round's refusals, as F18's fix does.
- [ ] **Since then.**, the opening paragraph: after its sentence ending "*…all owed.*" about §11, add one sentence: "§5 F18 records why, from the re-render after `feat_macos_run_gates_sandbox`, every macOS Run gates round failed two Seatbelt cases of the launcher's own suite, and its test-side fix."

**Verification:**

- `docs/sandbox-verification.md` has exactly one row whose first cell is `F18`, placed directly after F17. Its case titles match `cli/test/launch-sandboxed-gates.test.mjs` byte for byte: grep each of the three titles in both files.
- No SG row's `Observed` or `Verdict` cell changed (`git diff -U0 docs/sandbox-verification.md` touches no line beginning `| SG`).
- Re-run the story index's command derivation entry, `LC_ALL=C git grep -noE 'expectedSeatbeltProfile|launch-sandboxed-gates\.test\.mjs|\(sb[0-9]+\)|SG[1-6]([^0-9]|$)' -- '*.md' ':!harness-runs/**'`. Every file and line it lists falls within the story index's `## Scope register` rows, and every new hit sits in the three places this task wrote.
- Row F18 carries the reproduction command whole (no `…` stands in for any part of it), says the planning session's exact invocation was not kept, and labels the per-call messages as the reproduction's expected output, separate from the one message captured from a run.
- The new text names no absolute path on this machine (`<home>` and `<dir>` stay placeholders), as gate 6a requires.

### Task 1 — Make `expectedSeatbeltProfile` predict the launcher's credential rules on every outcome, and add case `(sb6)`

**Goal:** Make `cli/test/launch-sandboxed-gates.test.mjs` → `expectedSeatbeltProfile` predict exactly the `(deny file-read* (subpath "…"))` lines that `launch-sandboxed-gates.sh` writes for each credential path, whatever the outcome: present and resolvable, present with its canonical form unresolvable, or absent or refused. It must never throw on a refused path. `(sb1)` and `(sb5)` then pass both inside a macOS Seatbelt Run gates round and outside it. A new case, `(sb6)`, proves the unresolvable-canonical outcome outside any sandbox.

**Why, and what binds this task.**
- **The failure.** Inside a Seatbelt Run gates round, the round's own profile denies `file-read*` on the base profile's `.sandbox.credentials.files` under the account's real home. The helper walks those paths (`homes` includes `passwdHome(f, { dscl: true })`), `existsSync(q)` answers true, and `realpathSync(q)` throws `EPERM: operation not permitted, lstat '<home>/.ssh'`.
- **Owner decision (task prompt, Decided, 2026-12-11).** The fix is in the test, not the sandbox. No credential path is opened, and there is no `sandbox.optOut`. The helper degrades as the launcher does: where a canonical form cannot be resolved, it skips that canonical rule instead of throwing.
- **Measured by the planning session (2026-12-11, macOS 15.7.4, Node v22.23.2, `/bin/bash` 3.2.57).** With `<dir>/.ssh` a directory and `<dir>/.netrc` a file, both denied `file-read*`. The planning session's exact invocation was not kept; this is the reproduction that `docs/sandbox-verification.md` records (Task 2), re-runnable as one line after `mkdir -p <dir>/.ssh && : > <dir>/.netrc`:

  ```
  sandbox-exec -p '(version 1)(allow default)(deny file-read* (subpath "<dir>/.ssh") (subpath "<dir>/.netrc"))' /bin/bash -c 'for p in <dir>/.ssh <dir>/.netrc; do [ -e "$p" ] && echo "$p e-true" || echo "$p e-false"; [ -d "$p" ] && echo "$p d-true" || echo "$p d-false"; done; node -e "const fs = require(\"fs\"); for (const p of process.argv.slice(1)) { console.log(p, \"existsSync\", fs.existsSync(p)); for (const [n, f] of [[\"statSync\", fs.statSync], [\"lstatSync\", fs.lstatSync], [\"realpathSync\", fs.realpathSync], [\"realpathSync.native\", fs.realpathSync.native]]) { try { f(p); console.log(p, n, \"ok\"); } catch (e) { console.log(p, n, e.code, e.message); } } }" <dir>/.ssh <dir>/.netrc'
  ```

  - bash: `[ -e ]` false and `[ -d ]` false for both paths (`e-false`, `d-false`).
  - Node: `existsSync` true; `statSync`, `lstatSync`, `realpathSync` and `realpathSync.native` all throw code `EPERM`. The one message captured from a run is the Run gates round's `EPERM: operation not permitted, lstat '<home>/.ssh'` (task prompt); the per-call messages of the measurement were not kept. This file needs only the outcomes; the test header cites the record rather than restating it.
  - **Consequence:** inside the round, the launcher's `[ -e "$p" ] || continue` drops a refused path entirely and writes **no** literal rule either. A helper that keeps `existsSync` and only skips the canonical rule still expects a literal line the launcher never writes, and `(sb1)`/`(sb5)` keep failing. The existence test must therefore be `stat`-based. That is the "match the launcher's `[ -e ]` … on every outcome" the task prompt's second lead asks for, and it is still the owner's decision: degrade as the launcher does, and never throw.
- **The launcher is not changed** (task prompt, Out of scope). Its credential loop is `cli/templates/scripts/launch-sandboxed-gates.sh` → `lsg_seatbelt_profile_var`:
  ```bash
  [ -e "$p" ] || continue
  lsg_sb_path '(deny file-read* (subpath "' "$p" '"))' || return 1
  c="$(hr_canonical_path_nogit "$p")" || continue
  [ "$c" = "$p" ] || lsg_sb_path '(deny file-read* (subpath "' "$c" '"))' || return 1
  ```
  `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_canonical_path_nogit` works in three steps:
  - Where `[ -d "$p" ]` holds, it prints `cd -P "$p" && pwd -P`, or returns 1 if that `cd` fails.
  - Otherwise it normalises `p` lexically and walks up to the deepest ancestor for which `[ -d ]` holds.
  - It then prints that ancestor's `cd -P … && pwd -P` with the remaining tail appended, and returns 1 if that `cd` fails.

  The helper restates this contract in JavaScript. It never calls the library: assert against the contract, not the generator (`.claude/context/conventions.md` → `## The testing bar`).

**Where this task stops.** The bwrap arm's `expectedVector` is left as it stands. Its `mask` uses `statSync(p, { throwIfNoEntry: false })`, which would throw on `EPERM`, but no host reaches that today. On macOS, `passwdHome(f)` without `dscl` is empty because `getent` does not exist, so only the fixture home is read. On Linux, bubblewrap masks a credential path with a tmpfs or `/dev/null` instead of refusing it. The task prompt puts the bwrap arm out of scope unless the same exposure is reached, and it is not. The record of this finding in `docs/sandbox-verification.md` is **Task 2's**. This task edits no file under `docs/`.

### Targets

- `cli/test/launch-sandboxed-gates.test.mjs` — the helpers `canonicalAnyway` and `expectedSeatbeltProfile`, one new helper for the existence test, the new case `(sb6)`, and the file header.

**Work:**

- [ ] **The existence test.** Add a helper beside `present`, named for what it mirrors, for example `statable(p)`, with the doc comment *"What bash's `[ -e p ]` answers: `stat(2)`, following links, succeeds; any error, a refusal included, is false."* Implement it as `try { statSync(p); return true; } catch { return false; }`. Do **not** use `statSync(p, { throwIfNoEntry: false })`, which still throws `EPERM`. In `expectedSeatbeltProfile`'s credential loop, replace `if (!existsSync(q)) continue;` with this helper.
- [ ] **The canonical step mirrors `hr_canonical_path_nogit`, nullable.** Change `canonicalAnyway` to return `null` wherever `hr_canonical_path_nogit` returns 1, and never throw:
  - Where `isDir(p)` holds, return `p`'s resolved form, or `null` if it cannot be resolved. Do not fall through to the walk.
  - Otherwise, after the lexical walk, resolve the head the same way.
  - "Resolved" means `accessSync(dir, constants.X_OK)` followed by `realpathSync(dir)`, both inside a `try`, with any throw giving `null`. That is what `cd -P -- dir && pwd -P` needs: search permission on `dir` and a readable path to it. `accessSync` and `constants` are already imported.
  - Rewrite the doc comment as the mirror: *"…its canonical form as `hr_canonical_path_nogit` prints it, or `null` where that function returns 1."*
  - At its two `denyWrite` call sites in `expectedSeatbeltProfile`, skip the entry on `null`, as `lsg_deny_write_var`'s `|| continue` does. In the leaf branch, check the parent's result before appending `/${leaf}`.
- [ ] **The credential loop.** Replace `if (realpathSync(q) !== q) v.push(…realpathSync(q)…)` with `const c = canonicalAnyway(q); if (c !== null && c !== q) v.push(\`(deny file-read* (subpath "${c}"))\`);`. The literal rule is still pushed first, whenever the existence test holds. `expectedSeatbeltProfile` then contains no bare `realpathSync`. Rewrite its doc comment's clause *"each base-profile credential path that exists now, then its canonical form where that differs"* to *"each base-profile credential path for which `[ -e ]` holds now (a path a sandbox around this suite refuses is absent, as it is to the launcher), then its canonical form where it can be resolved and differs"*.
- [ ] **Case `(sb6)`**, placed after `(sb5)` and titled exactly `(sb6) Seatbelt: a credential path whose canonical form cannot be resolved gets its literal deny alone, and one that can gets both`. Task 2 cites this title verbatim.
  - **Setup.** `launcherFixture(t, { arm: 'seatbelt' })`. Create `link = join(f.root, 'home-link')` as a symlink to `f.home`. Then `chmod(join(f.home, '.ssh'), 0o000)`.
  - **Launch.** `f.launch([f.dir, LABEL], { HOME: link })`. Assert `[3, 'pending\n', '']`, collect with `f.collect(f.dir)` to `pass`, and wait for `f.exited`.
  - **Expected profile.** `await expectedSeatbeltProfile(f, f.dir, base, gateTmpdir(f), { home: link })`. Assert, with messages, that it contains `(deny file-read* (subpath "${link}/.ssh"))` and does **not** contain `(deny file-read* (subpath "${f.home}/.ssh"))`, because `cd -P` into a mode-`000` directory fails. Also assert it contains both `${link}/.netrc` and `${f.home}/.netrc`, because the canonical rule is still asserted where it can be resolved. Then call `assertProfile(f, expected)`.
  - **Root.** Skip the case with a stated reason when `process.getuid?.() === 0`, since mode `000` binds no root process.
  - **Teardown.** Restore `.ssh` to `0o700` in a `finally` around everything after the `chmod`, so the fixture's recursive teardown can read it.
  - **Why it proves the fix.** It fails on the old helper, whose `realpathSync(link/.ssh)` resolves through the link and pushes a canonical rule the launcher does not write.
- [ ] **The file header.**
  - In the rule paragraph, after *"against one built here from the contract's fixed lines and the fixture's own paths and profiles"*, add that each credential path is predicted as the launcher's `[ -e ]` and `hr_canonical_path_nogit` answer it, so a path a sandbox around this suite refuses (the macOS Run gates round's own Seatbelt profile denies the real home's credential paths) gets no rule, and a canonical form that cannot be resolved gets none (case `(sb6)`).
  - In the *Not covered* paragraph, add that the refused-path outcome (where `existsSync` and `[ -e ]` disagree) cannot be reproduced without a real Seatbelt profile, which no case applies. It is shown only by a Run gates round under the macOS Seatbelt launcher, and `docs/sandbox-verification.md` §5 F18 records the measurement.

**Verification:**

- Run `npm test --workspace cli -- test/launch-sandboxed-gates.test.mjs`, from the repository root, as one plain foreground command: it is this task's own edited test file. It passes with `(sb1)`, `(sb5)` and `(sb6)` among the passing cases. On a non-macOS host, `(sb6)` runs too, because the arm is set by the probe override and not by the host.
- Grep `expectedSeatbeltProfile` and `canonicalAnyway` for `existsSync` and for a bare `realpathSync` outside a `try`. Neither appears.
- The in-sandbox half of the task prompt's done-when, `(sb1)` and `(sb5)` passing in a Run gates round under the macOS Seatbelt launcher, is shown by this branch's own Run gates round. This unit runs nothing for it.
- `cli/templates/scripts/launch-sandboxed-gates.sh` and `cli/templates/scripts/lib/harness-run-lib.sh` are byte-unchanged (`git diff --name-only` lists neither).

- **Deviations from plan:**
  - **Assumption:** the "resolved" step is factored into one helper, `resolvedDir(dir)` (`accessSync(dir, X_OK)` then `realpathSync(dir)` in a `try`, `null` on any throw). Both `canonicalAnyway` branches call it. This is reversible because it only names the step the plan spells out inline.
  - **Evidence downgrade (bwrap arm, outside this change):** `npm test --workspace cli -- test/launch-sandboxed-gates.test.mjs` ran 31 tests and failed 6 of them: `(g)(h)`, `(k)`, `(r)`, `(q)`, `(t)` and `(n)`. All the Seatbelt cases passed, `(sb1)`, `(sb5)` and `(sb6)` included. The same six fail with this unit's change stashed (`HEAD` 87114b63: tests 30, pass 24, fail 6), so this change did not cause them. Each one is the bwrap arm's `expectedVector`, which this unit leaves untouched. The recorded vector carries `--tmpfs <real home>/.ssh` and `--tmpfs <real home>/.config/gh`, but the expected vector does not. The cause is that `launch-sandboxed-gates.sh` reads the passwd home through `dscl` on both arms when `getent` is absent ("`getent` where it answers, else `dscl`, since macOS has no `getent`"), while `expectedVector` calls `passwdHome(f)` without `dscl`. This contradicts the plan's **Where this task stops** premise that no host reaches the bwrap arm's real-home path on macOS. That arm is out of this task's scope, so it is not fixed here. The Run gates phase's whole-suite run will show the same six failures on a macOS host.

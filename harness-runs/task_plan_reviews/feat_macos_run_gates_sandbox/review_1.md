# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_3_plan.md` — the restated profile contract leaves out where Task 2 reads credential homes, so the ordered comparison cannot be built without reading Task 2's file**
   Task 2's profile item 6 emits `(deny file-read* (subpath "<p>"))` for each existing base-profile credential path. A `~/` entry is taken under `HOME` *and* under the account's passwd home, "read … from `getent` where it answers, else from `dscl . -read /Users/<user> NFSHomeDirectory`". Task 3's restatement of group 6 says only *"for each existing base-profile credential path, then its canonical form where that differs"*. It names neither the two homes nor the `dscl` fallback.

   The suite's current expected-vector builder places the second home through `passwdHome` (`cli/test/launch-sandboxed-gates.test.mjs`). That runs `getent passwd "$(id -u)"` only, and its doc comment reads *"empty where `getent` does not answer"*. macOS has no `getent`. So on a macOS host the launcher's new `dscl` branch adds deny lines for the real account home, e.g. `/Users/<user>/.ssh`, `/Users/<user>/.zshrc` and the other paths of the template's `.sandbox.credentials.files` that exist there. An expected list built from the restated contract and the suite's existing helper never contains those lines. On Linux both sides read `getent` and agree, so the gap shows only on macOS.

   Task 3's Verification forbids taking expected values from the launcher's output, and the task file is meant to be doable alone. So the implementer has no source for the rule except Task 2's file body.
   **Raised against:** "`(deny file-read* (subpath "<p>"))` for each existing base-profile credential path, then its canonical form where that differs." (task_3_plan.md, **The profile.**, group 6)
   **Must hold:** Task 3's file restates every rule Task 2 uses to produce a group-6 line, including which homes a `~/` entry is expanded under and how the passwd home is read on each host. Its Work bullet builds the expected group-6 lines by that same rule.
   **Class:** Wrong build
   **Failure:** If a maintainer runs `cli/test/launch-sandboxed-gates.test.mjs` from a terminal on macOS, with the Seatbelt run case's expected lines built from Task 3's restated contract and the suite's `getent`-only `passwdHome`, then the launcher's `dscl`-derived lines for the account home's existing credential paths have no expected counterpart, and the ordered comparison fails against a correct launcher.
   **Fix:** In `task_3_plan.md` → **The profile.**, group 6: state that `<p>` is each `~/` entry taken under `HOME` and under the passwd home, read from `getent` where it answers and otherwise from `dscl . -read /Users/<user> NFSHomeDirectory`, and each absolute entry as is, all in the base's order. In the **The Seatbelt arm's run.** Work bullet: require the expected list's homes to be read by that same rule, extending `passwdHome` with the `dscl` fallback and keeping its doc comment true. Alternatively, have the case pin both homes to fixture paths through a stated seam that Task 2 defines in `task_2_plan.md` and Task 3 restates.

## Should Fix
- **Story index (`feat_macos_run_gates_sandbox_story_plan.md`) — `Top risks:` is six sentences, and it carries one task's test mechanics.** Step 7 (a) admits 2–3 sentences and keeps one task's own work in its file. *"Task 3 proves group leadership with `kill(-pid, 0)` and ends the round with `TERM`"* is a test case. The Context sits exactly at the 500-word cap (`awk` count: 500). Cut the paragraph to three sentences and leave the mechanics in `task_2_plan.md` and `task_3_plan.md`. No consumer's step fails on the sentence count, so this is not graded Must Fix.
- **`task_2_plan.md` — the no-`setsid` branch is left to a trial.** *"Confirm on bash 3.2 that the job's PGID is its PID. If it is not, use `/usr/bin/perl …`"* makes the shipped branch depend on a measurement the unit takes in its own session. That session may not be on bash 3.2, and in the macOS session sandbox the setuid `ps` is refused. State one form, `set -m`, and let Task 3's `process.kill(-pid, 0)` case hold it. Alternatively, ship the `perl` fallback unconditionally where `setsid` is absent.
- **Scope register gap, disposition (ii), carried from round 0 and still present: D1 does not reach the launcher's bwrap-only statements written in other words.** Re-running round 0's wider pattern set over D1's pathspecs reaches these sites, none of them a row:
  - `cli/templates/claude/settings.autonomous.json` → `_README` `CREDENTIALS ARE DENIED ON BOTH SIDES` (*"inside its own `bwrap` sandbox"*). Task 4's Verification allows one `_README` string only.
  - `examples/notes-app/.claude/settings.autonomous.json` → the same entry, the rendered copy.
  - `docs/cli.md` §6 → **Credentials are denied on both sides.**
  - `docs/cli.md` §7 → the `profile-sandbox` bullet.
  - `docs/development.md` → the second `gate-sandbox` leg row (*"under the launcher's own bwrap sandbox"*).
  - `docs/sandbox-record.md` §2 **Why each.** → the launcher bullet (Task 7).
  - `docs/sandbox-record.md` §6 residual 5 (Task 7).
  - `docs/sandbox-record.md` residual 13's heading and **The fact and the route.** (Task 7).
  - `docs/sandbox-verification.md` → the *"9 result lines, all `pass`"* run record.
  - `cli/src/doctor/checks.ts` → `SANDBOXED_WRAPPER_CONSEQUENCE` and its doc comment. Its output says only the bubblewrap arm refuses when the excluded entry is missing; after Task 2 the macOS preflight refuses too.
  - `cli/src/generators/outerLoopScripts.ts` → the launcher row's doc comment.

  None is operative text that fails, so this is a Should Fix. Corrected D1, strictly wider: append `-e "own \`bwrap\`" -e "bwrap\` sandbox" -e "bwrap sandbox" -e "\`bwrap\` and \`setsid\`" -e "On a bubblewrap host the gate run"` to its pattern list, keeping its pathspecs.
- **Scope register gap, disposition (i): D5 reaches ledger rules that have no row.** Re-walking D5's decision rule reaches these `harness-runs/lessons.md` rules:
  - *"Attribute a measured effect to one rule family only after a control run…"* (a measured figure).
  - *"A measurement script stores and reports every reading in full…"* (a measured figure).
  - *"A recovery for an unattended run's failure covers every execution mode the failure reaches…"* (an execution environment).
  - *"An opt-in switch for a run behaviour whose benefit holds in every execution mode…"* (an execution environment).
  - *"When a trust check meets a file an actor outside your control creates on every run…"* (trust inputs).

  Add a row for each, with its disposition.
- **`task_2_plan.md` — `sandbox-exec` is resolved from `PATH`** (carried from round 0). macOS ships it at `/usr/bin/sandbox-exec`, and the preflight already names `/usr/bin/true` absolutely. Use the absolute path, or state in the header why `PATH` is kept. Residual 5 then grows by one enforcer.
- **`task_2_plan.md` / `task_7_plan.md` — `(allow default)` leaves every Mach/XPC service open except the four named** (carried from round 0, not verified here, because this run cannot apply a profile). A daemon that acts for its caller, such as a network or keychain service, would be a route outside the profile's network and credential denials. State it as a residual in THE SEATBELT PROFILE and in residual 13 → **What it does not hold**, owed by an §11 row. Alternatively, deny `mach-lookup` by default with a stated allow-list.

## Nice to Have
- `task_2_plan.md` → **The header.** does not list the opening comment (*"under a `bwrap` sandbox of this script's own"*) or THE TARGET IS READ AS DATA ONLY (*"Outside the `bwrap` vector …"*) among the paragraphs to update. Task 2's own Verification already reads the arm against *"`sandbox-exec`'s argument vector"*.

# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` and `task_3_plan.md` — the Seatbelt profile's device-node line is outside the cross-task contract the suite compares against**
   Task 2's profile builder, item 3, ends with *"one line allowing writes to the device nodes a process writes … The implementer settles the line's exact members and states them in the header."* That line carries paths (`/dev/null`, `/dev/stdout`, `/dev/stderr`, `/dev/tty`, `/dev/fd/…`). Task 3's restated contract says *"The path-carrying lines are exactly:"* and lists the target and tmpdir allows, the `denyWrite` denies, the built-in denies and the credential denies, but not the device-node line. Task 3's Work bullet then asks to *"Compare every path-carrying line of `sbx-profile.txt`, in order, against a list built here from the fixture's profiles with `jq`"*. Its Verification forbids taking expected values *"from the launcher's output"*. So the one source for that line's members is the launcher, which Task 3 may not read. The interface between the two tasks is undefined.
   **Raised against:** "one line allowing writes to the device nodes a process writes … The implementer settles the line's exact members and states them in the header." (task_2_plan.md); "The path-carrying lines are exactly:" (task_3_plan.md)
   **Must hold:** Every line of the Seatbelt profile that Task 3 compares is defined, byte for byte, in Task 2's file and restated in Task 3's. Any line Task 3 leaves out of the comparison is named there as excluded, with how it is asserted instead.
   **Class:** Wrong build
   **Failure:** If Task 3's implementer compares every path-carrying line of `sbx-profile.txt`, in order, against a list built from the restated contract and the fixture's profiles, as its Work and Verification bullets require, then the device-node write line Task 2 emits has no expected counterpart, and the case fails against a correct launcher. Otherwise the implementer must read the expected line off the launcher, which Task 3's Verification forbids.
   **Fix:** In `task_2_plan.md`, profile item 3, state the device-node line's exact text: the operation, the filter form and every member, in order. In `task_3_plan.md` → **The profile.**, restate that line verbatim among the path-carrying lines. Alternatively, have `task_3_plan.md` name it as excluded from the ordered comparison and assert it verbatim on its own.

2. **`task_2_plan.md` — two profile items are left to be settled by trial on a real macOS host, which a unit in this run cannot do**
   Profile item 7 says *"The implementer settles these lines' exact forms on a real macOS host and states them in the header"*. These are the name-resolution, Apple Events and Launch Services lines. Item 3 leaves the device-node line's members to the implementer too. The unit implementer runs inside the run's session. There, running `sandbox-exec` to try a profile is refused: this review, dispatched in this same run, issued `/usr/bin/sandbox-exec -p '(version 1)(allow default)' /usr/bin/true` and got *"Permission to use Bash has been denied because Claude Code is running in don't ask mode"*. The plan's own premise is also that applying a second Seatbelt profile inside the session's sandbox fails (`task_6_plan.md` SG6, `task_7_plan.md`). The step also contradicts the index's *"Every measured fact is taken by hand after the merge, never as a unit's evidence."*
   **Raised against:** "The implementer settles these lines' exact forms on a real macOS host and states them in the header."
   **Must hold:** Task 2's file states the exact text of every profile line it requires. Lines whose effect is unmeasured are marked as derived and owed to a named `docs/sandbox-verification.md` §11 row. No step asks the unit to try a profile on a host.
   **Class:** Wrong build
   **Failure:** If the Task 2 implementer runs `sandbox-exec` inside this run to settle item 7's lines, as its Work bullet asks, then the call is refused at the permission layer, as this review's identical call was. The unit then either ships lines nobody settled or stops with a blocker.
   **Fix:** In `task_2_plan.md`, write out every line of items 3 and 7: the `mach-lookup` global names denied (`com.apple.dnssd.service` and the Launch Services names `open` uses), the `appleevent-send` form and the device-node line. Have the THE SEATBELT PROFILE paragraph mark them as derived and unmeasured, owed by SG3, SG5 and SG6. Remove *"on a real macOS host"* and the implementer-settles wording.

## Should Fix
- **Story index (`feat_macos_run_gates_sandbox_story_plan.md`) — `Top risks:` is six sentences.** Step 7 (a) of the writer's process admits 2–3 sentences. The Context is also at the 500-word cap by its own `awk` count. Cut the paragraph to three sentences, and move the "Task N guards it by …" mechanics into the owning per-task files. This is graded Should Fix because no parser reads the sentence count, so no observable failure follows.
- **Scope register gap, disposition (ii): sites no derivation entry reaches.** D1 and D2 miss the launcher's bwrap-only statements that use other wording. Each of these sites needs a row:
  - `cli/templates/claude/settings.autonomous.json` → `_README` entry `CREDENTIALS ARE DENIED ON BOTH SIDES` (*"inside its own `bwrap` sandbox"*). No task changes it: Task 4's verification allows one `_README` string only.
  - `examples/notes-app/.claude/settings.autonomous.json` → the same entry. This is the rendered copy.
  - `docs/cli.md` §6 → **Credentials are denied on both sides.** (*"inside its own `bwrap` sandbox"*). No task changes it.
  - `docs/cli.md` §7 → the `profile-sandbox` bullet.
  - `docs/development.md` → the second `gate-sandbox` leg row (*"under the launcher's own bwrap sandbox"*).
  - `docs/sandbox-record.md` §2 **Why each.** → the launcher bullet (Task 7).
  - `docs/sandbox-record.md` §6 → residual 5 (Task 7).
  - `docs/sandbox-record.md` §6 → residual 13's heading and **The fact and the route.** (Task 7).
  - `docs/sandbox-verification.md` → the gate-sandbox result line of the run that recorded *"9 result lines, all `pass`"*.
  - `cli/src/doctor/checks.ts` → `SANDBOXED_WRAPPER_CONSEQUENCE` and its doc comment.
  - `cli/src/generators/outerLoopScripts.ts` → the launcher row's doc comment.

  None is operative text that fails, so this is a Should Fix. Corrected derivation entry D1, strictly wider: append `-e "own \`bwrap\`" -e "bwrap\` sandbox" -e "bwrap sandbox" -e "\`bwrap\` and \`setsid\`" -e "On a bubblewrap host the gate run"` to D1's pattern list, keeping its pathspecs. Consider owning the two credentials paragraphs in Tasks 4 and 8. After this change they state the bubblewrap arm only.
- **Scope register gap, disposition (i): D5 reaches lessons with no row.** Re-walking D5's decision rule ("execution environment", "hand measurement", "trust inputs") reaches three `harness-runs/lessons.md` rules that have no row:
  - *"A recovery for an unattended run's failure covers every execution mode the failure reaches…"*
  - *"Attribute a measured effect to one rule family only after a control run…"*
  - *"When a trust check meets a file an actor outside your control creates on every run…"*

  Add a row for each, with its disposition.
- **`task_2_plan.md` — `sandbox-exec` is resolved from `PATH`.** macOS ships it at `/usr/bin/sandbox-exec`, and the preflight already names `/usr/bin/true` absolutely. Resolving the sandbox binary from the inherited `PATH` carries residual 5 (`docs/sandbox-record.md`) over to an enforcer that has a fixed path. Use the absolute path, or state in the header why `PATH` is kept.
- **`task_2_plan.md` — `(allow default)` leaves every Mach/XPC service open except the three named.** Some of those services can act outside the profile for the worker. One example is a daemon that makes network requests for the caller, such as `nsurlsessiond`. Another is the keychain through `securityd`. This was not verified here. Have the THE SEATBELT PROFILE paragraph, and Task 7's residual 13 **What it does not hold**, state that residual explicitly, or deny `mach-lookup` by default with a stated allow-list.
- **No task owns `cli/src/doctor/checks.ts` → `SANDBOXED_WRAPPER_CONSEQUENCE`.** Its text says the launcher refuses only *"on a bubblewrap host"* when its excluded entry is missing. After Task 2, a macOS profile missing the entry refuses too, through the preflight. This is inaccurate output wording, with no failing step.

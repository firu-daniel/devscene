When `/devscene:branch-start-plan-autonomous` is run by hand from a terminal (the command's **manual / interactive** entry point), Phase G should run the Run gates in-session, under the session's own settings, unsandboxed. Today it is refused, and the run cannot reach Phase D without a human working around the flow.

## Why

Seen on `fix_seatbelt_tests_credential_lstat` (#581), 2026-12-11. The engine was started by hand inside that branch's run copy (a clone the registry records with `copy_kind: clone`), not by the watcher. Phase G round 1 issued the autonomous fork's `<gate_launcher>`:

```
bash <main>/scripts/launch-sandboxed-gates.sh <run copy> task_round_1
```

It exited 2 with:

```
launch-sandboxed-gates.sh: the run registry records no per-run profile for 'fix_seatbelt_tests_credential_lstat': the gate sandbox takes its protected paths from the session's own profile
```

G.1 treats a launcher that prints no stdout line as `<escalate>` (origin `Phase G gates`) and forbids falling back to the run form, so the run stopped there.

The session itself had no sandbox: none of the project `.claude/settings.json`, `.claude/settings.local.json` or the user's `~/.claude/settings.json` has a `sandbox` key.

## Where the gap is

- `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract — bindings` binds `<gate_launcher>` to `launch-sandboxed-gates.sh` with no arm for the manual / interactive entry point. The command file (`plugin/commands/branch-start-plan-autonomous.md` → `## Two entry points, one engine`) says the manual entry point runs under the session's own settings. The semi-autonomous forks already bind `<gate_launcher>` to `none` for exactly that reason ("this flow runs under the session's own settings, in which `init` writes no sandbox block").
- `cli/templates/scripts/launch-sandboxed-gates.sh` answers `in-session` only when the main checkout's `.claude/settings.autonomous.json` has `.sandbox.enabled: false` (check 4). It has no way to tell a hand-started session from a watcher-launched one. In a run copy it then requires the registry's `run_profile`, which only the watcher writes (check 8), and refuses without it.
- The same reasoning probably applies to `/devscene:branch-start-user-review-fix-autonomous` and its fork's `<gate_launcher>`. Worth checking in the same change.

## What to decide

How the manual entry point reaches the in-session run form. For example:

- the autonomous forks give `<gate_launcher>` an entry-point-dependent value: the launcher when headless (watcher), `none` when manual; or
- the launcher answers `in-session` when it is not launched for a watcher run (no `run_profile` recorded for a clone target), instead of refusing.

Both `<gate_launcher>` and the launcher's refusal lines are quoted by other plugin files and tests (`cli/test/launch-sandboxed-gates.test.mjs` case `(k)` asserts the "records no per-run profile" refusal), so the change has to update every file that quotes them.

## Related

#581 also found that six bwrap-arm cases of `cli/test/launch-sandboxed-gates.test.mjs` (`(g)(h)`, `(k)`, `(r)`, `(q)`, `(t)`, `(n)`) fail when the suite runs unsandboxed on macOS and pass under a Seatbelt profile that denies the credential paths. Once this issue lets a terminal session run the gates unsandboxed, those six will fail there. They are being fixed on `fix_seatbelt_tests_credential_lstat`, not here.


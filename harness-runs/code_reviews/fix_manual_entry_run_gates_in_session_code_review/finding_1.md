### 1. The manual arm's reason for never issuing the launcher is false in the main checkout

**File:** `plugin/instructions/plan_orchestration_instructions_autonomous.md` and `plugin/instructions/user_review_fixes_instructions_autonomous.md`, each → `## Mode contract — bindings`, the `<gate_launcher>` row — "it takes the gate sandbox's protected paths from the per-run profile the watcher records, and a hand-started session has none"; and `cli/test/gate-launcher-entry-points.test.mjs`, the header comment — "A hand-started session has no per-run profile for"

Both autonomous forks' new manual / interactive arm says:

> Never issue the launcher here, in the main checkout or in a run copy: it takes the gate sandbox's protected paths from the per-run profile the watcher records, and a hand-started session has none.

The reason after the colon is true only in a run copy. In the main checkout, `cli/templates/scripts/launch-sandboxed-gates.sh` never reads a per-run profile:

- Check 8 sets `profile="$base"`, which is `<main>/.claude/settings.autonomous.json`, when `HR_TARGET_KIND` is `main`.
- Check 6 refuses the main checkout only when `hr_registry_foreign_copy_var` finds a live run of another working copy in the registry. With no such run, it accepts the target.

So a hand-started session in the main checkout, with no other run live, is not refused for want of a per-run profile, which is what the row says. The instruction itself ("Never issue the launcher here") is correct, and so is the decision the story index records: the manual entry point runs under the session's own settings and binds `none`. Only the stated reason is wrong. The row's opening clause ("this entry point runs under the session's own settings, …") already gives the reason the arm binds `none`, so the false clause is rationale the orchestrator does not act on (`.claude/context/plugin.md` → `## Writing agent prose`, "Drop rationale the agent does not act on").

The new suite's header makes the same claim without the run-copy scope: "A hand-started session has no per-run profile for the launcher to read, so a launcher issued there can only be refused."

This was confirmed by reading `cli/templates/scripts/launch-sandboxed-gates.sh` (check 6, check 8 and the header's check list) and `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_registry_foreign_copy_var`. The launcher was not run against a main checkout.

**Fix:**

1. In **both** `plugin/instructions/plan_orchestration_instructions_autonomous.md` and `plugin/instructions/user_review_fixes_instructions_autonomous.md`, in the `<gate_launcher>` row under `## Mode contract — bindings`, replace

   ```
   Never issue the launcher here, in the main checkout or in a run copy: it takes the gate sandbox's protected paths from the per-run profile the watcher records, and a hand-started session has none.
   ```

   with

   ```
   Never issue the launcher here, in the main checkout or in a run copy.
   ```

   Make the same edit in both files so the two rows stay byte-identical. Case (a) of `cli/test/gate-launcher-entry-points.test.mjs` asserts `===` between them.

2. In `cli/test/gate-launcher-entry-points.test.mjs`, in the header comment, replace

   ```
    * the core's G.1 issues the run form on `none`. A hand-started session has no per-run profile for
    * the launcher to read, so a launcher issued there can only be refused.
   ```

   with

   ```
    * the core's G.1 issues the run form on `none`. In a run copy, a hand-started session has no
    * per-run profile for the launcher to read, so a launcher issued there can only be refused.
   ```

3. This fix edits `cli/test/gate-launcher-entry-points.test.mjs`, so run that file alone, from the repository root, as one plain foreground command: `npm test --workspace cli -- test/gate-launcher-entry-points.test.mjs`. Every case must still pass. No case asserts the removed clause, and case (d) builds its violating rows from the markers and the launcher command, which are unchanged.

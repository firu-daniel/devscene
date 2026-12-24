### 1. The removed-setting warning tells an adopter to delete a key their installed watcher may still read

**File:** `cli/src/config/check.ts` (`REMOVED_SETTINGS`) — "so its value changes nothing and the key can be deleted"
**File:** `docs/config.md` (**A removed setting.**) — "Delete it from `devscene.config.json` by hand"
**File:** `docs/cli.md` (`config` severity bullet) — "nothing reads it, and the key can be deleted"
**Class:** Wrong action from operative text
**Failure:** If an adopter with `execution.scriptDrivenPlanning` `true` and scripts written by 0.7.2 deletes the key because `doctor` says it can be deleted, then their next headless run goes to an engine session, with no `planning driver off` line, and the configured `endOfRunChecks` are not applied.

The CLI and the run watcher do not upgrade together. The watcher and its library are copies in the adopter's `scriptsDir`. A plain `init` keeps an existing copy, and only `init --upgrade` replaces it (`docs/cli.md` → `### Updating an adopted repository`). So the new CLI can run `doctor`, `init`, `config list` or `config set` over a repository whose watcher still reads the key.

In that state the message is false, and following it switches the driver off:

- The earlier library's `hr_script_driven_planning` returns `1` for an absent key: `hr_cfg_scalar_var "execution.scriptDrivenPlanning" || return 1`.
- The earlier watcher logs a reason only for statuses `2` and `0`. On `1` it starts one engine session and logs nothing.
- Only the run driver applies `endOfRunChecks` (`docs/config.md` §5), so that run gets none.

The adopters affected are the ones who opted in. `doctor` also prints an `outer-loop-scripts` warning naming `init --upgrade`, but as a separate line, and nothing says it must come before the deletion. `init`, `config list` and `config set` print the removed-setting message without that warning.

The story index knows about this order for this repository only: "Until then the old copy of the watcher finds no setting and sends this repository's headless runs to an engine session."

Confirmed by reading, not by a run. The earlier code was read in this repository's own copies, `scripts/autonomous-watcher.sh` and `scripts/lib/harness-run-lib.sh`, which this branch does not re-render, and matches the lines this branch removes from `cli/templates/scripts/`.

**Fix:** put the upgrade before the deletion everywhere the deletion is advised. Keep the setting a warning, whatever its value.

1. `cli/src/config/check.ts` → `REMOVED_SETTINGS`, replace the message with:

   ```ts
   message:
     'this setting was removed: the run watcher this CLI ships takes the run driver for every headless run, whatever the value. Run `npx devscene init --upgrade` first, because an older watcher still reads the key; after that the key can be deleted',
   ```

2. `docs/config.md`, **A removed setting.** Replace the sentence "Delete it from `devscene.config.json` by hand: `config set` removes no key, and refuses to write this one." with:

   > Run `npx devscene init --upgrade` before you delete it: a watcher an earlier release wrote still reads the key, and without it sends every headless run to an engine session. Then delete it from `devscene.config.json` by hand: `config set` removes no key, and refuses to write this one.

3. `docs/cli.md`, the `config` severity bullet. Replace "nothing reads it, and the key can be deleted." with:

   > no script this CLI ships reads it, and the key can be deleted once `init --upgrade` has replaced the scripts an earlier release wrote.

4. `cli/test/removed-setting.test.mjs`. Replace the `REPORTED` pattern and its comment, so the suite holds the order:

   ```js
   /** What the report must say of the key, on the one line that names it: removed, upgrade first, then delete. */
   const REPORTED = /execution\.scriptDrivenPlanning: .*was removed.*init --upgrade.*can be deleted/;
   ```

   The pattern in `cli/test/config-set-removed-setting.test.mjs` still matches and needs no edit.

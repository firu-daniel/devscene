### 1. A configured script reached through a linked directory leaves the real file writable

**File:** `cli/src/generators/writeProtection.ts` (`protectedPaths`) — "const target = linkTarget(path);"
**Class:** Wrong behaviour
**Failure:** If an adopter whose `tools` directory is a symbolic link to `shared` lists `tools/check.sh` in `endOfRunChecks` and runs `init`, then the generated profile holds no `denyWrite` entry and no `Edit` deny rule for `shared/check.sh`, the file the check runs.

`linkTarget` looks only at the last path segment: it returns `undefined` unless the script itself is a symbolic link. When one of its parent directories is the link, `protectedPaths` names `<main>/tools/check.sh` and never `<main>/shared/check.sh`. An edit made under the second spelling matches no rule naming that file, and the end-of-run step will run those bytes outside the sandbox. The task prompt requires the profile to refuse edits to the main checkout's copy of every script a check and its fix run.

Confirmed with a probe, `bash scripts/scratch-run.sh harness-runs/scratch/<probe>.mjs`, which called the compiled `protectedPaths` on a temporary tree with `tools -> shared`: `protected tools/check.sh: true`, `protected shared/check.sh: false`. Not executed: an actual `Edit` call under the rendered profile. That half is read from the `Edit(/<path>)` rules `fileToolDenyRules` builds.

**Fix:**

1. In `cli/src/generators/writeProtection.ts`, add this beside `linkTarget`, which stays as it is for the Python packages' loop:

   ```ts
   /** The file `script` resolves to in `repoRoot` when it, or a directory on its path, is a symbolic link; `undefined` when none is, or it does not resolve. */
   function resolvedElsewhere(repoRoot: string, script: string): string | undefined {
     try {
       const resolved = realpathSync(join(repoRoot, script));
       return resolved === join(realpathSync(repoRoot), script) ? undefined : resolved;
     } catch {
       return undefined;
     }
   }
   ```

   In the `endOfRunCheckScripts` loop, replace `const target = linkTarget(path);` with `const target = resolvedElsewhere(repoRoot, script);`, and end that entry's reason with `which resolves to it` instead of `which links to it`.

   The same probe route showed this function returning `shared/check.sh` for a linked directory and for a linked script, and `undefined` for a plain, a dangling and an absent script, also when `repoRoot` is itself reached through a link.

2. In the same file, correct the two statements of the set. In the module header, "and, where one is a symbolic link, the file it resolves to" becomes "and, where one is reached through a symbolic link, the file it resolves to". In `protectedPaths`' doc comment, "with the file a linked one resolves to" becomes "with the file one reached through a symbolic link resolves to".

3. In `cli/test/end-of-run-checks-protection.test.mjs`, add a case: in a `wiredFixture`, create the directory `shared` holding `check-machine-paths.sh`, link `tools` to it, configure `[MACHINE_PATHS]`, run `init --force`, and call `assertDenied` for both `join(dir, CHECK)` and `join(dir, 'shared', 'check-machine-paths.sh')`.

4. Make the two documents match:
   - `docs/config.md`, the `endOfRunChecks` row: "and to the target of one that is a symbolic link" becomes "and to the file it resolves to when it is reached through a symbolic link".
   - `docs/cli.md`, the paragraph opening "Everything that runs outside the sandbox is write-protected on both sides": "and, where one is a symbolic link, the file it resolves to, in the main checkout alone" becomes "and, where one is reached through a symbolic link, the file it resolves to, in the main checkout alone".

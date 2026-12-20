### 4. `check.ts` says `doctor` checks that an `endOfRunChecks` script exists, and it does not

**File:** `cli/src/config/check.ts` (module header) — "a `treeGuards[].test` file or an `endOfRunChecks` script is"

The header's filesystem bullet now says that whether an `endOfRunChecks` script is really there "is `doctor`'s job". `cli/src/doctor/checks.ts` has a `tree-guards` check for `treeGuards[].test`, and nothing that reads `endOfRunChecks` or calls `endOfRunCheckScripts`. A misspelled script path is therefore reported by nothing, while this comment says it is. Confirmed by searching `cli/src` for `endOfRunCheck`: the only files are `config/model.ts`, `config/check.ts` and `generators/writeProtection.ts`.

**Fix:** correct the comment. Adding a `doctor` check is not part of this branch. Replace the bullet with:

```ts
 * - **Anything about the filesystem** — whether a configured directory exists, is writable, or
 *   whether a `conventions` document or a `treeGuards[].test` file is really there. That is
 *   `doctor`'s job, not a shape check's, and a shape check that touched the disk could not be run
 *   against a config held in memory. Nothing checks yet that an `endOfRunChecks` script exists.
```

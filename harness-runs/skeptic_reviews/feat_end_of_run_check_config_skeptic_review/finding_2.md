### 2. `docs/config.md` says a remote job refuses a change to a linked script's real file, and it does not

**File:** `docs/config.md` (§5, the `endOfRunChecks` row) — "A remote job refuses a branch that changed one of them"

The sentence before it lists two things the profile protects: every script named, and the file one resolves to when it is reached through a symbolic link. "One of them" therefore covers both, but the remote job compares only the named paths.

`JOB_SURFACES_CHECK` (`cli/src/doctor/checks.ts`) takes its list from `jobSurfacePaths`, which calls `protectedPaths` with the placeholder root `/harness-placeholder/repo` (`cli/src/generators/writeProtection.ts` → `placeholderProtectedPaths`). Nothing exists there, so `resolvedElsewhere` catches the error and returns `undefined`, and the real file is never in the list.

With `tools/check.sh` a link to `shared/check.sh`, a branch that edits `shared/check.sh` changes no listed path: the link itself is unchanged in git. The `job-surfaces` check passes, and an adopter relying on this row has an unguarded script in a remote job. Listing the real file in `helpers` closes the gap, because a named path is always compared.

Confirmed by reading those functions. Not executed: `doctor --job-surfaces` on a repository with a linked script.

This is Should Fix because the row describes the tool and no step in it fails; no run applies the checks in this release.

**Fix:** in that row, replace "A remote job refuses a branch that changed one of them ([`remote-execution.md`](remote-execution.md))." with:

```
A remote job refuses a branch that changed a script the entry names ([`remote-execution.md`](remote-execution.md)), but does not compare the file a linked one resolves to: list that file in `helpers` as well.
```

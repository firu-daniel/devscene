### Task 3 — Write-protect every script a configured check or fix runs

**Goal:** Make the generated unattended profile refuse edits to the main checkout's copy of every script that a configured end-of-run check and its fix run.

**Depends on:** Task 2, which exports from `cli/src/config/model.ts`:

- `endOfRunCheckScripts(config: HarnessConfig): readonly { path: string; name: string }[]` — every repo-relative script path the `endOfRunChecks` entries list, each once, with the name of the entry that lists it. It is empty when the key is absent, and it never returns an absolute path, a `.` or `..` segment, or a glob or shell character.

**Why they are protected.** A later branch runs these scripts from the main checkout, outside the sandbox. Anything that runs there must not be writable from inside it, which is the rule `cli/src/generators/writeProtection.ts` exists to enforce.

**Where this task stops.** It protects what the entries name. Only the main checkout's copy is protected: a run copy's copy is never run, so a run may still edit it on its branch.

### Targets

- `cli/src/generators/writeProtection.ts`
- `cli/test/end-of-run-checks-protection.test.mjs` (new)

**Work:**

- [ ] `writeProtection.ts` → `protectedPaths`: after the shipped Python packages' entries, add one `file` entry per path of `endOfRunCheckScripts(config)`, at `join(repoRoot, path)`, with a reason naming the check, such as `the end-of-run check machine-paths runs the main checkout's copy of it outside the sandbox`. Skip a path that already has a `file` entry. `applyWriteProtection`, `doctor`'s `profile-write-protection` check and `jobSurfacePaths` all read this answer, so none of them needs its own change.
- [ ] In the same place, where the script is a symbolic link in the main checkout, also add the file it resolves to, as the Python packages' links are handled. An absent or dangling link adds nothing. Share that resolution with the existing loop rather than copying it.
- [ ] Update the module header's statement of the set and `protectedPaths`' doc comment to include these scripts, the main checkout's copy alone.
- [ ] `end-of-run-checks-protection.test.mjs`, modelled on `cli/test/flows-protection.test.mjs`, with the cases listed under **Verification**. Every fixture lives under the system temp directory.

**Verification:**

`end-of-run-checks-protection.test.mjs` passes, with these cases:

- With one entry that has a `check`, a `fix` and a helper, `init --force` renders a profile holding a `sandbox.filesystem.denyWrite` entry and an `Edit` deny rule for each of the three absolute paths in the main checkout.
- A script that is a symbolic link has its target protected too.
- With the key absent and with `endOfRunChecks: []`, the rendered profiles are byte-identical and neither mentions an end-of-run check.
- `copySurfacePaths` carries none of the three, and `jobSurfacePaths` carries all of them.
- A script listed by two entries gives one protected path.

In the diff, nothing outside the new entries changes what `protectedPaths` returns, so a repository with no check configured gets the profile it gets today.

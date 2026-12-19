### Task 7 — Document the setting, the protected scripts and the narrowed gate 6a

**Goal:** Say in the project's documentation what `endOfRunChecks` is, what a check and a fix must do, and that no run applies them yet; and correct the text that describes the write-protected set and gate 6a.

**Depends on:** Tasks 1 to 6. The facts to document:

- **The key.** `endOfRunChecks` is an optional array, default `[]`. An entry has `name` (`^[a-z][a-z0-9-]*$`, unique in the list), `check` and `fix` (repo-relative script paths), and optional `helpers` (every other script the two run). An unknown key, a missing field, a path outside the repository, or a path with a space, glob or shell character is refused, naming the entry as `endOfRunChecks[<i>]`.
- **The protection.** The generated profile denies writes to the main checkout's copy of every script the entries name, and to the target of one that is a symbolic link. A run copy's copy is not protected. A remote job refuses a branch that changed one of them, because the scripts are job surfaces.
- **Gate 6a.** `scripts/check-machine-paths.sh` now covers the files git tracks or would add, except `.claude/settings.autonomous.json`. It exits 0 with no hit, 1 with hits and 2 when it could not run. It matches `$HOME` only where the directory name ends there, skips symbolic links, and reports a binary file without showing the line. `scripts/fix-machine-paths.sh` makes a path under the checkout root repo-relative, turns any other path under the home directory into `~/…`, and reports a binary file without changing it. In a Run gates round 6a is still report-only.

### Targets

- `docs/config.md`
- `docs/cli.md`
- `docs/remote-execution.md`
- `docs/development.md`

**Work:**

- [ ] `docs/config.md` → §5: add an `endOfRunChecks` row after `treeGuards`, with the key's facts above, *no run applies these checks in this release*, and a pointer to the passage in the next bullet. Say that the key reaches an existing permission profile through `npx devscene init --upgrade`, in a fenced block in that passage.
- [ ] `docs/config.md`, below the table: a passage on what an entry's scripts must do.
  - **Both:** take no argument, act on the whole tree of the checkout holding the working directory, and find their helpers from their own location, because the main checkout's copy will run outside the sandbox against another checkout. Run no script of the checkout they act on, leave the files git ignores alone, and list every helper, since an unlisted one is not protected.
  - **A check:** change nothing, exit 0 when the tree passes and non-zero when it does not, and print what it found.
  - **A fix:** be deterministic and dispatch no agent, change nothing when the check passes, leave the tree passing its check, and exit non-zero when it cannot.
- [ ] `docs/cli.md` → §6, *"Everything that runs outside the sandbox is write-protected on both sides"*: add these scripts to the listed set, the main checkout's copy alone. `docs/remote-execution.md`: add them to the sentence listing the paths of `jobSurfacePaths`.
- [ ] `docs/development.md` → §5, gate 6: replace the account of 6a's `grep` pipeline, its exclusions and the dropped `grep` error with the gate 6a facts above, and name the fix script as the way to clear a hit. Keep the paragraphs on gate 6b. Replace the passage that leaves the conflict with `.claude/settings.autonomous.json` open with its outcome: git ignores the file and the check skips it, because it needs its absolute paths.
- [ ] `docs/development.md`, elsewhere: correct each sentence saying that 6a skips a place by name, prints in a self-adopted checkout by design, or searches with `grep`. They are in the Run gates paragraph on `test_run_logs/`, the gate 6e paragraph, and the gate 13 paragraph on the Python caches, which 6a leaves out because git ignores them.

**Verification:**

- Each file `git grep -nE "check-machine-paths|[Gg]ate 6a|\b6a\b" -- docs/development.md` reports has no sentence left that contradicts the gate 6a facts above.
- `docs/config.md` says that no run applies the checks yet, and every command a reader is meant to run is in a fenced block, one command per line.
- The fields, patterns and exit statuses in the documentation match `schemas/devscene.config.schema.json` and the scripts' headers.
- No example in the changed text names a real home directory.

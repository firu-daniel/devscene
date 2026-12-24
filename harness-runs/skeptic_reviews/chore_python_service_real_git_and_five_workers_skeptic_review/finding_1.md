### 1. Gate documentation says two test cases still reach the shim on a Mac, and this branch adds two more

**File:** `docs/development.md` → `## 5. Verifying a change`, the paragraph opening "**Nine of the sixteen run unattended" — "Two cases still reach the shim on a Mac, each for a few `git` calls."

That sentence lists every test case that still runs Apple's `/usr/bin/git` shim inside a round. The branch edits the same paragraph and adds two cases to `cli/test/python-service.test.mjs` that also run it, without updating the list:

- *"no lookup, no link directory and no line about git: uname prints Linux"*
- *"a failed lookup costs one stderr line: uv sees the shim, and the exit status is unchanged"*

**Why they reach it.** Both build their fixture with `shim` set and without `otherGit`, so `buildFixture` sets `gitDirs` to `[]` and the child's `PATH` is the stub directory, then `/usr/bin:/bin`. The round's own link to the real `git` is not on that `PATH`. In the first case the `uname` stub answers `Linux`, and in the second the `xcrun` stub exits 1, so `scripts/python-service.sh` makes no link. It then calls `git` to place the repository root, through `hr_script_root` in `scripts/lib/harness-run-lib.sh` (`git -C "$d" rev-parse --show-toplevel`). On a Mac that `git` is `/usr/bin/git`, the real shim. The cases themselves assert that `uv` sees `/usr/bin/git`. The first case runs the script twice and the second three times, one root lookup each.

**Symptom.** A maintainer who looks for the remaining shim calls in a round, for example because `xcodebuild` still starts, reads a list that is missing two of the four cases. Nothing fails, so this is not a Must Fix.

This was confirmed by reading the test fixture, the wrapper and `hr_script_root`. The two cases were not run, and the other `cli` suites were not searched for further cases.

**Fix:** in that paragraph, replace

```
Two cases still reach the shim on a Mac, each for a few `git` calls.
```

with

```
Four cases still reach the shim on a Mac, each for a few `git` calls.
```

Then, directly after the sentence that ends "so `git` resolves through the system's default directories." and before "A Python command run outside a round uses the real `git` too", insert:

```
*"no lookup, no link directory and no line about git: uname prints Linux"* and *"a failed lookup costs one stderr line: uv sees the shim, and the exit status is unchanged"* in `cli/test/python-service.test.mjs` run `scripts/python-service.sh` with no real `git` to find on purpose, so its own `git` call resolves to `/usr/bin/git`.
```

Edit the text in place, on its existing line, and add no line break: `docs/security-research/05-dependencies-and-supply-chain.md` cites later parts of this file by line number. Change no test.

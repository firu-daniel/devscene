### Task 5 — Prove the machine-paths check and fix against throwaway repositories

**Goal:** Cover `scripts/check-machine-paths.sh` and `scripts/fix-machine-paths.sh` with suites that run them in throwaway git repositories.

**Depends on:** Task 4, which wrote both scripts over `scripts/lib/machine-paths.mjs`. The contract to test:

- Both take no argument and act on the git checkout holding the working directory, from any directory inside it.
- They cover tracked files and untracked files git does not ignore. They leave out `.claude/settings.autonomous.json` even when tracked, ignored files, symbolic links, tracked files missing from disk, and any path with a symbolic link among its parent directories below the checkout root.
- A hit is `$HOME` as literal text, unless the next character is an ASCII letter, a digit, `_` or `-`, or is a `.` followed by one of those.
- The check exits 0 with no hit, 1 with hits, and 2 when it could not run. It prints a hit as `./<path>:<line>:<text>`, and a binary file as `./<path>: binary file names the home directory`.
- The fix turns `<root>/a/b` into `a/b`, `<root>/` at the end of a path into `./`, a bare `<root>` into `.`, and any other `$HOME` into `~`. It exits 0 when no hit is left, 1 when one is (a binary file, which it never rewrites), and 2 when it could not run. It prints `fixed: ./<path>` for each file it rewrites.
- Exit 2 always prints a line on stderr.

### Targets

- `cli/test/check-machine-paths.test.mjs`
- `cli/test/fix-machine-paths.test.mjs` (new)
- `cli/test/no-container-home-paths.test.mjs` (header comment only)

**Set-up both suites share.** Each case makes a directory under `os.tmpdir()`, resolves it with `realpath`, uses it as `HOME`, and creates the repository inside it with `runGit`, so the checkout root lies under the home directory. Where a case needs an ignored file, the repository has its own `.gitignore`. Neither suite reads a tree of this repository, so neither owes a `treeGuards` entry.

**Work:**

- [ ] `check-machine-paths.test.mjs`: rewrite the header and the cases for the new contract, removing the case for the dropped `grep` error and the one for the temporary file, neither of which exists any more. Cover a hit in a tracked file, in a new file git does not ignore, and in a tracked file that matches an ignore rule; a clean tree; and a run from a subdirectory that still reports a hit elsewhere in the tree.
- [ ] The same suite's silent cases: an ignored file, `.claude/settings.autonomous.json` both tracked and untracked, a symbolic link to a file that holds a hit, a tracked `d/f` whose directory `d` has been replaced by a symbolic link to a directory outside the repository holding an `f` with a hit, a tracked file deleted from disk, and the names `<HOME>2/x`, `<HOME>-b/x` and `<HOME>.bak/x`. Its exit-2 cases: an argument, `HOME` empty, `HOME` set to `/`, and a directory outside any git checkout, each with a line on stderr.
- [ ] `fix-machine-paths.test.mjs`, rewriting: one file holding every form, compared byte for byte with the expected text. Include a path under the root, the root with and without a trailing slash, the root in quotes, two hits on one line, another path under the home directory, a bare home directory, and the sibling directory `<root>-feat_x/a`, which becomes `~/<root name>-feat_x/a`. The check exits 0 afterwards.
- [ ] `fix-machine-paths.test.mjs`, leaving alone: a file mixing CRLF line ends, bytes that are not valid UTF-8 and no final newline keeps all of them, and an executable file keeps its mode; a tree where the check passes is identical after the fix, modification times included; ignored files and `.claude/settings.autonomous.json` keep their bytes; with a tracked `d/f` whose `d` has been replaced by a symbolic link to a directory outside the repository holding an `f` with a hit, the outside `f` keeps its bytes; a binary file keeps its bytes, is named on stderr and gives exit 1; a second run changes nothing; and no temporary file is left behind.
- [ ] `no-container-home-paths.test.mjs`: its header says gate 6a's `grep` matches a bare substring. Correct that sentence to say this test matches a bare substring and is stricter than gate 6a, which requires the directory name to end there. Change no code.

**Verification:**

- `check-machine-paths.test.mjs` and `fix-machine-paths.test.mjs` pass, and so does `no-container-home-paths.test.mjs`, which this task edits.
- No case runs either script with a working directory inside this checkout.

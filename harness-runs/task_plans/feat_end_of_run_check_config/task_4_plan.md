### Task 4 — Narrow the machine-paths check to committable files and add its fix script

**Goal:** Make `scripts/check-machine-paths.sh` fail when a file that git tracks or would add names the running user's home directory, and add `scripts/fix-machine-paths.sh`, which rewrites those paths.

**Where this task stops.** Task 5 replaces the cases in `cli/test/check-machine-paths.test.mjs` that describe the old behaviour and adds the fix's suite. Task 6 lists the scripts in `devscene.config.json`. Task 7 updates `docs/development.md`. Gate 6a stays report-only: `gate_report` in `scripts/run-gates.sh` reads output and ignores the exit status, and its call line must not change, because `cli/test/run-gates-report-gate.test.mjs` asserts it.

### Targets

- `scripts/lib/machine-paths.mjs` (new)
- `scripts/check-machine-paths.sh`
- `scripts/fix-machine-paths.sh` (new)
- `scripts/run-gates.sh` (comments only)

**The contract Task 5 tests**

**How they run.** Both scripts take no argument and act on the git checkout holding the working directory, whole tree, from any directory inside it. Each finds `lib/machine-paths.mjs` from its own location, never from the checkout it acts on, because a later step runs the main checkout's copy against another checkout. Neither runs any script of the checkout it acts on.

**Files covered.**

- The list is `git -c core.fsmonitor=false ls-files -z --cached --others --exclude-standard`, run from the checkout root, each path once. A tracked file that matches an ignore rule is still covered.
- `.claude/settings.autonomous.json` at the checkout root is left out, tracked or not.
- A path that is missing, or is not a regular file by `lstat`, is skipped. That leaves out symbolic links, submodules and device nodes.
- A path is also skipped when any of its parent directories below the checkout root is a symbolic link, tested with `lstat` on each one before the file is read or a temporary file is made. `git ls-files` still lists a tracked `d/f` after `d` has been replaced by a link, and `lstat` of `d/f` follows that link, so without this test the fix could rewrite a file outside the checkout.

**What counts as a hit.** `$HOME`, with trailing slashes removed, as literal bytes, followed by something that ends the directory name. A hit does not count when the next character is an ASCII letter, a digit, `_` or `-`, or is a `.` followed by one of those. So `/Users/ann` does not match in `/Users/anna/x` or `/Users/ann.bak/x`, and does in `/Users/ann/x`, `"/Users/ann"` and `/Users/ann.` at the end of a sentence. What comes before the match is never tested.

**The rewrite.** At each hit, in this order:

1. The checkout root, ended by the same rule, followed by one or more slashes and more path: the root and those slashes are removed.
2. The checkout root followed by slashes and then the end of the path (end of file, whitespace, a quote, a backquote, a backslash, or one of `)]}>,;:|`): `./`.
3. The checkout root alone: `.`.
4. Any other hit: `$HOME` becomes `~`, and the rest of the path stays.

The sibling `<root>-feat_x/a` therefore becomes `~/…/<root name>-feat_x/a`, never `-feat_x/a`. `git rev-parse --show-toplevel` prints a resolved path, so when `$HOME` goes through a symbolic link, spell the root as `$HOME` plus its path below the resolved home. A root outside the home directory has no hits of its own.

**Exit status.**

| | 0 | 1 | 2 |
|---|---|---|---|
| check | no hit | at least one hit, each printed on stdout | could not run |
| fix | no hit is left | a hit is left, each file named on stderr | could not run |

*Could not run* covers an argument, an empty or relative `$HOME` or one that is `/`, no git checkout, a failing `git`, a missing `node`, and a covered file that cannot be read or written. It always prints a line on stderr naming the cause, because gate 6a reads silence as a pass.

**Work:**

- [ ] `scripts/lib/machine-paths.mjs`: implement the contract once, with a `check` and a `fix` mode and only `node:` imports. Read and write files as bytes, so a file that is not valid UTF-8 keeps every other byte. The header states the rule the module enforces: the check and the fix share one definition of a covered file and of a hit.
- [ ] The check mode prints each hit line as `./<path>:<line>:<text>`, the form the script prints today. A file holding a NUL byte is binary: it prints `./<path>: binary file names the home directory`. Check changes nothing.
- [ ] The fix mode writes only a file whose content changes, through a temporary file in the same directory that is renamed over it, keeping the file's mode and removing the temporary file on every exit path, signals included. It names a binary file and leaves it unchanged, then scans again and reports what is left. It prints `fixed: ./<path>` for each file it rewrites.
- [ ] `scripts/check-machine-paths.sh` and `scripts/fix-machine-paths.sh`: thin `bash` wrappers that run the module in their mode and return its status. Replace the check's header, whose exclusion list, filters and dropped `grep` error no longer exist, with what it covers, why ignored files and the permission profile are left out, and its exit statuses. Give the fix the same kind of header.
- [ ] `scripts/run-gates.sh`: correct the comments that describe the old script: the one above `gate()` saying gate 6a's script pipes, the 6a arm's mention of filters and the dropped `grep` error, and the 6e arm's claim that 6a prints in a self-adopted checkout by design. Change no command.

**Verification:**

- By reading `scripts/lib/machine-paths.mjs`: one function, used by both modes, builds the file list. It takes paths only from the `git ls-files` command above, drops `.claude/settings.autonomous.json` at the checkout root, and skips a path that is a symbolic link or lies below one. Task 5's suites prove this behaviour in throwaway repositories, and gate 6a itself runs in the Run gates phase, not in this task.
- In the diff of `scripts/run-gates.sh`, only comment lines change.
- `scripts/fix-machine-paths.sh` is not run in this checkout: cleaning its existing hits is not this branch's work.

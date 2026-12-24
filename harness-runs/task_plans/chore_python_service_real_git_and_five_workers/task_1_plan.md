### Task 1 — Run every `scripts/python-service.sh` command on the real `git`

**Goal:** Where `git` resolves to Apple's `/usr/bin/git` shim, everything a `scripts/python-service.sh` command starts, tests and probes included, finds the real `git` first on `PATH`. Nothing else about any command changes.

**How it works today.** `scripts/lib/gate-git-lib.sh` → `gg_use_real_git <link_dir>` does this for a Run gates round only. It finds the real binary with `xcrun --find git`, puts a directory holding only a `git` link first on `PATH`, and prints its result on stdout with a `run-gates: git:` prefix. `scripts/python-service.sh` cannot call it as it is: `run serve-mcp` speaks a protocol on stdout, and callers read the `check` lines there.

**What this task leaves to others.** Task 3 owns every test of this behaviour in `cli/test/`. Task 5 owns the text in `docs/development.md`.

### Targets

- `scripts/lib/gate-git-lib.sh`
- `scripts/python-service.sh`

**Work:**

- [ ] **`gate-git-lib.sh`: split the lookup from the message.** Keep Bash 3.2, the `gg_` / `gg__` names, no shell option set, and "a failure leaves `PATH` as it was".
  - `gg_git_is_shim` returns 0 only when `uname -s` prints `Darwin` and `command -v git` is the same file as `/usr/bin/git`. Otherwise it returns 1. It prints nothing and never calls `xcrun`.
  - `gg_link_real_git <link_dir>` holds the lookup, link, `--version` check and `PATH` change that `gg_use_real_git` does today. It prints nothing and always returns 0. It sets `GG_REAL_GIT` to the real path on success and `GG_GIT_REASON` to today's reason text on failure. The other one is empty, and both are empty when `git` is not the shim.
  - `gg_use_real_git <link_dir>` calls it and prints exactly the two lines it prints today, on stdout. `scripts/run-gates.sh` needs no edit for this.
  - Update the header: `scripts/python-service.sh` and `cli/test/python-service.test.mjs` also use the library, and the purpose is no longer a round only.
- [ ] **`python-service.sh`: call it before the script's first `git` call.** Do this right after `script_dir` is set, before `hr_script_root` and the `git rev-parse` fallback.
  - Source `lib/gate-git-lib.sh` only when it is readable. When it is not, print nothing and go on.
  - Only when `gg_git_is_shim` succeeds, create a directory with `mktemp -d "${TMPDIR:-/tmp}/devscene-python-git.XXXXXX"`, make the path absolute if `TMPDIR` is relative (as `scripts/run-gates.sh` does for `tmp_dir`), and call `gg_link_real_git "<that directory>/git-bin"`. On every other host no directory is created.
  - On success print nothing. When `mktemp` or the lookup fails, print one line on stderr, `python-service: git: could not find the real git behind Apple's /usr/bin/git shim (<reason>); running with the shim, which can be much slower`, and run the command as before. For a `mktemp` failure the reason is `could not create a temporary directory`.
- [ ] **Remove the directory on every exit the script controls.** Set an `EXIT` trap that removes the link, `git-bin` and the directory by name, never recursively. It must not change the exit status. Add no `INT` or `TERM` trap outside `container-test`, so a signal ends the other commands as it does today. Two places need care:
  - `container-test` sets its own `EXIT` trap, which would replace this one. Its trap must run `teardown` and then this cleanup.
  - `probe` ends in `exec`, which runs no trap. Keep the `exec` when no directory was created. When one was, run the same command as a child and `exit` with its status unchanged.
- [ ] **Header of `python-service.sh`.** Add a `WHICH git` paragraph: which binary the commands use, that only `git` changes, what happens when the real one is not found, and that a call inside a round already finds the round's link and changes nothing. Add the temporary directory to `WHERE IT WRITES`. Keep the `# PROVIDES: provision` line exactly as it is.

**Verification:**

- `scripts/run-gates.sh` still gets the same two `run-gates: git:` lines, byte for byte, and `gg_use_real_git` keeps its one-argument form.
- Reading `python-service.sh` top to bottom, no `git` call and no library function that calls `git` runs before the lookup.
- Nothing the change adds writes to stdout.
- `check` starts this script again for each leg. The child finds the parent's link, which is not the shim, so it creates no second directory.
- `bash scripts/typecheck.sh` passes.

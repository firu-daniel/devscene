### 3. The new library suite calls Apple's shim itself in five cases

**File:** `cli/test/gate-git-lib.test.mjs` (`DRIVER`) — "echo "child=$(bash -c 'git --version')""

`DRIVER` runs `git --version` in every case, on a `PATH` of the stub directory and then `/usr/bin:/bin`. In five cases `gg_use_real_git` correctly leaves that `PATH` alone and no other `git` is planted: *a host that is not Darwin* and the four *a failed lookup* cases. On a Mac each of those calls therefore runs Apple's `/usr/bin/git` shim during gate 4. The task prompt asks that every `git` call looked up on `PATH` during a round reaches the real binary, and `docs/development.md` → `## 5. Verifying a change` says "One case still reaches the shim on a Mac", naming a different suite.

None of the five cases asserts `child`. Only *the shim is replaced by a link to the git xcrun names* does.

This was found by reading the suite; no call to the shim was traced.

**Fix:** run the child only when `git` resolves to the link. In `DRIVER`, replace

```sh
echo "child=$(bash -c 'git --version')"
```

with

```sh
# Only through the link: any other answer here is the host's own git, Apple's shim on a Mac.
[ "$(command -v git)" = "$1/git-bin/git" ] && echo "child=$(bash -c 'git --version')"
```

No assertion changes: the success case still finds `child: 'real-git'` in its `deepEqual`, and `DRIVER` sets no `-e`, so a false test does not stop it. Leave `docs/development.md` as it is; its sentence becomes true. The unit's one test run is `npm test --workspace cli -- test/gate-git-lib.test.mjs`.

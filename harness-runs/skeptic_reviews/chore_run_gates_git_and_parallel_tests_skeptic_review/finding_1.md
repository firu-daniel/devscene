### 1. The gate documentation says one test case still reaches Apple's shim, but two do

**File:** `docs/development.md` → `## 5. Verifying a change`, the paragraph opening "**Nine of the sixteen run unattended" — "One case still reaches the shim on a Mac:"

The branch adds a sentence saying that one case still reaches `/usr/bin/git` during a round, and names the empty-`PATH` case in `cli/test/outer-loop-scripts.test.mjs`. A second case does too: *"a shell with no PATH is warned, and told what the installed unit carries"* in `cli/test/daemon.test.mjs`. Its second `daemon install` run passes `PATH: undefined`. With no `PATH`, the system looks `git` up in its default directories, so the round's link directory is never consulted. The case's own doc comment says this is deliberate: "with the variable absent, `execvp` falls back to the system default directories, where both live."

It runs in gate 4 of every full round on a Mac, because it is skipped only on a host with no service manager. The symptom is small: a few shim calls per round. A maintainer who traces shim calls after the merge would find some that the documentation says cannot exist. No gate result changes, so this is a Should Fix.

**Executed probe.** `bash scripts/scratch-run.sh harness-runs/scratch/skeptic_no_path.mjs` ran the built CLI's `daemon install --force --dry-run` in a throwaway repository, once with a link directory first on `PATH` and once with no `PATH`. `git`'s own trace recorded each call and whether `SDKROOT` and `CPATH` were set, which Apple's shim sets and a direct call does not:

| `PATH` | The CLI's `git rev-parse --show-toplevel` call |
|---|---|
| Link directory first | started as `git`; neither variable set |
| Unset | started as `/Applications/Xcode.app/Contents/Developer/usr/bin/git`; `SDKROOT` and `CPATH` set by the shim |

The throwaway repository had no `devscene.config.json`, so both runs stopped after that call. The test's own fixture is wired and goes further. The test itself was not run.

**Fix:** in that paragraph of `docs/development.md`, replace

```markdown
One case still reaches the shim on a Mac: *"an empty inherited PATH still reaches the tools the run needs"* in `cli/test/outer-loop-scripts.test.mjs` gives the watcher an empty `PATH` on purpose, so its few `git` calls resolve through the watcher's own fallback directories.
```

with

```markdown
Two cases still reach the shim on a Mac, each for a few `git` calls. *"an empty inherited PATH still reaches the tools the run needs"* in `cli/test/outer-loop-scripts.test.mjs` gives the watcher an empty `PATH` on purpose, so `git` resolves through the watcher's own fallback directories. *"a shell with no PATH is warned, and told what the installed unit carries"* in `cli/test/daemon.test.mjs` runs the CLI with no `PATH` on purpose, so `git` resolves through the system's default directories.
```

Do not change either test: giving it a `PATH` would remove what it checks. The fix edits documentation only, so it needs no test run.

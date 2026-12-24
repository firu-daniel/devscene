# Review plan meta-review — iteration 0

## Should Fix
1. **The replacement text gives a wrong reason for one of the two cases** — refers to review finding #1. File: `finding_1.md`, the text to insert under `**Fix:**`.
   The text says both cases "run `scripts/python-service.sh` with no real `git` to find on purpose". That holds for *"a failed lookup costs one stderr line…"*, whose `xcrun` stub exits 1. It does not hold for *"… uname prints Linux"*: there the `xcrun` stub would name a real `git`, but the `uname` stub prints `Linux`, so `gg_git_is_shim` returns 1 and no lookup is made. The case asserts exactly that (`takeXcrunCalls()` is empty). The conclusion, that the script's own `git` call resolves to `/usr/bin/git`, is right for both. This was confirmed by reading `cli/test/python-service.test.mjs` (`buildFixture` and both cases) and `scripts/lib/gate-git-lib.sh`; no case was run.
   **Fix:** in `finding_1.md`, replace "with no real `git` to find on purpose, so its own `git` call resolves to `/usr/bin/git`" with "so that it does not switch to the real `git`, the first because its `uname` stub prints `Linux` and the second because its `xcrun` stub fails, so its own `git` call resolves to `/usr/bin/git`".

2. **The Context gives no clean-pass rationale for the `cli` and `devscene-flow-host` layers** — refers to "Structure". File: the index, `## Context`.
   The diff touches `cli/test/` and `devscene-flow-host/README.md`. The Context names them as reviewed, but gives reasons only for the scripts and the documentation. This is not a Must Fix: reading the diffs of both against their conventions documents showed no defect the review missed, so no wrong result follows.
   **Fix:** in the index, add one sentence to `## Context` for each of the two layers, saying what was checked against its conventions document and that nothing was found.

### 2. The fix turns a `//`-spelled checkout path into an absolute path

**File:** `scripts/lib/machine-paths.mjs` (`rewrite`) — "out += text.slice(done, at);"
**Class:** Wrong behaviour
**Failure:** If the fix runs on a committable file holding `Edit(//Users/ann/repo/a/**)`, with `/Users/ann` the home directory and `/Users/ann/repo` the checkout, then the file holds `Edit(/a/**)`, an absolute path instead of the repo-relative `a/**`, and the check passes.

The match starts at the second slash, so the first one stays in front of whatever replaces the path. Under the checkout root that yields `/a`. Elsewhere under the home directory, `//Users/ann/x` yields `/~/x`, which does not start with `~/`. The task prompt requires a repo-relative path and `~/` in those two cases. The spelling is this project's own: `fileToolDenyRules` writes `Edit(//…)` rules, and run artifacts quote them.

Confirmed with a probe, `bash scripts/scratch-run.sh harness-runs/scratch/<probe>.mjs`, which ran `scripts/fix-machine-paths.sh` in a temporary repository: `Edit(/<HOME>/repo/a/**)  =>  Edit(/a/**)`, exit 0.

**Fix:** drop the extra leading slashes, only where they open a path, so `file:///…` and `$DIR//…` keep theirs.

1. In `scripts/lib/machine-paths.mjs`, after the `SLASHES` constant:

   ```js
   /** What may stand before a path. Slashes after one of these, or at the start of a file, belong to the path. */
   const PATH_OPENERS = ' \t\n\v\f\r"\'`([{<>,;=|';
   ```

   In `rewrite`, replace `out += text.slice(done, at);` with:

   ```js
   let start = at;
   while (start > done && text[start - 1] === '/') start -= 1;
   const opensPath = start === 0 || PATH_OPENERS.includes(text[start - 1]);
   out += text.slice(done, opensPath ? start : at);
   ```

   What counts as a hit does not change.

2. In `cli/test/fix-machine-paths.test.mjs`, add these rows to `forms` in the case "every form is rewritten, the check passes afterwards, and a second run changes nothing":

   ```js
   [`Edit(/${root}/a/**)`, 'Edit(a/**)'],
   [`Edit(/${home}/x/**)`, 'Edit(~/x/**)'],
   [`file://${root}/a`, 'file://a'],
   [`$DIR/${home}/x`, '$DIR/~/x'],
   ```

   A probe running the module with this change, and Finding 3's, gave exactly these results and left every existing form as it is today.

**Deviations from plan:**

- The `cli` layer landed step 2 only; step 1 edits `scripts/`, which is the `general` layer's, dispatched after it. Until step 1 lands, `npm test --workspace cli -- test/fix-machine-paths.test.mjs` fails in the case "every form is rewritten, the check passes afterwards, and a second run changes nothing", on the two `Edit(/…)` rows only; the other 5 cases pass. That the new rows pass with step 1 rests on a probe, not on this suite: `bash scripts/scratch-run.sh harness-runs/scratch/<probe>.mjs` ran `scripts/fix-machine-paths.sh` over a temporary copy of the module carrying step 1's change, and all 15 forms came out as expected. The `general` layer reruns the test file after step 1.

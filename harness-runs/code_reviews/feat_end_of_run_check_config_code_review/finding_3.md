### 3. The fix corrupts the path of a sibling directory named after the checkout plus `+`, `@`, `~` or a non-ASCII letter

**File:** `scripts/lib/machine-paths.mjs` (`rewrite`) — "matchLength(NAME_GOES_ON, text, rootEnd) === 0;"
**Class:** Wrong behaviour
**Failure:** If the fix runs in the checkout `/Users/ann/repo` on a committable file naming `/Users/ann/repo+x/a`, then the file holds `.+x/a`, a path that does not exist, instead of `~/repo+x/a`, and the check passes.

`NAME_GOES_ON` knows only ASCII letters, digits, `_`, `-` and a `.` before one of those. Any other character is read as the end of the checkout's name, so a sibling such as `repo+x`, `repo@2`, `repo~` or `repoé` is taken for the checkout root and replaced with `.`. The original location is lost. The story index names this as its first risk: a path damaged by matching a prefix. The task prompt requires any path under the home directory but outside the checkout to start with `~/`.

Confirmed with a probe, `bash scripts/scratch-run.sh harness-runs/scratch/<probe>.mjs`, which ran `scripts/fix-machine-paths.sh` in a temporary repository: `<HOME>/repo+x/a  =>  .+x/a`, `<HOME>/repo@2/a  =>  .@2/a`, `<HOME>/repo~/a  =>  .~/a`, `<HOME>/repoé/a  =>  .é/a`.

**Fix:** treat those characters as a possible continuation of the checkout's name, in the root test only. The hit then falls through to `~/…/repo<rest>`, which is right whether or not the name goes on. Do not widen `NAME_GOES_ON`: it also decides what is a hit, and a dash or curly quote after the home directory must still be one.

1. In `scripts/lib/machine-paths.mjs`, after the `NAME_GOES_ON` constant:

   ```js
   /** Matches what may continue the checkout's name. The root is then written from `~`, which holds either way. */
   const ROOT_NAME_MAY_GO_ON = /[+@~%#=\x80-\xff]/y;
   ```

   In `rewrite`, the `isRoot` expression becomes:

   ```js
   const isRoot =
     rootEnd !== -1 &&
     text.startsWith(spelledRoot, at) &&
     matchLength(NAME_GOES_ON, text, rootEnd) === 0 &&
     matchLength(ROOT_NAME_MAY_GO_ON, text, rootEnd) === 0;
   ```

2. In `cli/test/fix-machine-paths.test.mjs`, add these rows to `forms` in the case "every form is rewritten, the check passes afterwards, and a second run changes nothing":

   ```js
   [`${root}+x/a`, '~/repo+x/a'],
   [`${root}@2/a`, '~/repo@2/a'],
   [`${root}~/a`, '~/repo~/a'],
   [`${root}é/a`, '~/repoé/a'],
   ```

   A probe running the module with this change, and Finding 2's, gave exactly these results and left every existing form as it is today.

**Deviations from plan:**

- The `cli` layer landed step 2 only; step 1 edits `scripts/`, which is the `general` layer's, dispatched after it. Until step 1 lands, `npm test --workspace cli -- test/fix-machine-paths.test.mjs` fails in the case "every form is rewritten, the check passes afterwards, and a second run changes nothing", on the four new rows only; the other 5 cases pass. That the new rows pass with step 1 rests on a probe, not on this suite: `bash scripts/scratch-run.sh harness-runs/scratch/<probe>.mjs` ran `scripts/fix-machine-paths.sh` over a temporary copy of the module carrying step 1's change, and all 19 forms came out as expected. The `general` layer reruns the test file after step 1.
- The `general` layer landed step 1 as written. `npm test --workspace cli -- test/fix-machine-paths.test.mjs` then passed, 6 of 6 cases, the four new rows included, so that claim no longer rests on the probe.

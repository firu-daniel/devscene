# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 1's pattern rewrites globs and import aliases as machine paths** — refers to review finding #1. File: `harness-runs/code_reviews/feat_clarification_digest_driver_code_review/finding_1.md`.
   The defect the finding reports is real and stays a Must Fix. Its fix is too wide. Step 1's `(?<![^\W_])(?<![.~/!}}\-])` opens a path after any `*` or `@`, so a glob segment or an alias whose first name is also a directory under `/` (`bin`, `etc`, `tmp`, `dev`, `home`, and `lib` on Linux) now counts as a path of this machine. The code as the branch leaves it keeps all of these unchanged. The task prompt allows only one change to quoted text, the rewriting of this machine's own paths, and the story's second top risk is a project path being mistaken for one. The finding does not mention the loss, and none of step 4's cases shows it.

   A probe ran both patterns, with Finding 2's check included. Command: `bash scripts/scratch-run.sh harness-runs/scratch/meta_review_scrub_probe.py`. The macOS roots were the real names under `/`; the Linux roots were a hand-written list of the usual ones.

   | Quoted text | Branch as it is | With Finding 1's fix |
   |---|---|---|
   | `**/bin/cli.js` | unchanged | `**cli.js (machine path)` (macOS and Linux) |
   | `packages/*/bin/cli.js` | unchanged | `packages/*cli.js (machine path)` (macOS and Linux) |
   | `src/**/etc/app.conf` | unchanged | `src/**app.conf (machine path)` (macOS and Linux) |
   | `**/tmp/cache/*.json` | unchanged | `***.json (machine path)` (macOS and Linux) |
   | `packages/*/lib/index.js` | unchanged | `packages/*index.js (machine path)` (Linux) |
   | `"@/lib/utils"` | unchanged | `"@utils (machine path)"` (Linux) |

   The same probe gave the results the finding claims for its own cases.

   **Class:** Wrong build
   **Failure:** If the implementer follows step 1 of `finding_1.md` ("add: `_QUOTED_URL_OR_PATH`"), then the run driver commits a question quoting the glob `**/bin/cli.js` as `**cli.js (machine path)`.
   **Fix:** In `finding_1.md`, keep the finding and its grade, and narrow the fix:
   - Make the pattern tell emphasis from a glob. For example, accept a `*` or `_` run as an opener only when the run starts a line or follows whitespace or an opening bracket or quote, is not directly after a backtick, and the same run closes the emphasis later on the line. A `*` after `/` is always a glob.
   - Make `@` tell a file argument (`@/private/tmp/run-1/args`) from an alias (`"@/lib/utils"`), or drop `@` from the fix and say so.
   - Add the six texts above to step 4 as cases that stay unchanged, with `bin`, `etc`, `tmp` and `lib` in that test's `roots`, beside the emphasis cases that must be scrubbed.
   - In step 3, have the docstring's "Deliberately not covered" list name whatever shape the narrowed pattern still misses or still rewrites wrongly.
   - Run the narrowed pattern over both sets of cases before recording the results.

   If the title or the list of shapes changes, for example because `@` is dropped, update the `### 1.` heading and the **Finding 1** readiness entry in `harness-runs/code_reviews/feat_clarification_digest_driver_code_review.md` to match.

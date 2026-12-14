# Review plan meta-review — iteration 1

## Should Fix
1. **Finding 2's check misses a device file followed directly by `|`, `&` or `:`** — refers to review finding #2. File: `harness-runs/code_reviews/feat_clarification_digest_driver_code_review/finding_2.md`.
   Step 2 compares `path.rstrip("*_.”’")` with `_DEVICE_FILES`. A matched path runs to the next `_DELIMITERS` character, and `|`, `&`, `:` and `?` are not in that set. So these quoted texts are still rewritten with both findings' edits applied:

   | Quoted text | With both fixes |
   |---|---|
   | `2>/dev/null\|\|true` | `2>null\|\|true (machine path)` |
   | `2>/dev/null\|grep x` | `2>null\|grep (machine path) x` |
   | `x >/dev/null&` | `x >null& (machine path)` |
   | `to /dev/null: ok` | `to null: (machine path) ok` |

   Probe: `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/meta_review_round1_probe.py`, which applied the code blocks of both finding files to the module's source in memory, with the names under `/` on this macOS host as `roots`. Every test case the two finding files list passed, with each fix alone and with both.
   **Fix:** In `finding_2.md`, match a device file at the start of the path followed by its end or by a character that cannot continue a file name, and add the four texts above to step 4's unchanged cases.

2. **Finding 1's "Deliberately not covered" entries leave out two shapes** — refers to review finding #1. File: `harness-runs/code_reviews/feat_clarification_digest_driver_code_review/finding_1.md`.
   The same probe gave:
   - `` `**/private/tmp/r/a.md**` `` (emphasis directly after a backtick) stays unchanged.
   - `**/api/v1/x:/private/tmp/r/a.md**` stays unchanged, where the branch as it is scrubs the second path. The new emphasis alternative takes both paths as one match, and its first segment is not in `roots`. The same text without the emphasis already stays unchanged on the branch.

   Both are rare, and neither affects the cases the finding is about.
   **Fix:** In `finding_1.md`, step 3, name both shapes in the *"Deliberately not covered"* entries, or narrow the pattern so that they are scrubbed.

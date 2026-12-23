# Review plan meta-review — iteration 0

## Should Fix
1. **The fix's docstring sentence claims more than the new code does** — refers to review finding #1. File: `finding_1.md`, step 3.
   Step 3 adds to the module docstring: *"so no other text of the entry is ever returned as a path"*. The code of steps 1 and 2 still returns same-line text that has no separator the grammar knows. A probe of that code, `bash scripts/scratch-run.sh harness-runs/scratch/<file>.py`, gave:

   | `entry` text | Result with the fix |
   |---|---|
   | `existing: a/ONE.md screen: src/a` | `docs/a/ONE.md screen: src/a` |
   | `existing: a/ONE.md;screen: b` | `docs/a/ONE.md;screen: b` |
   | `existing: a/ONE.md, b/TWO.md` | `docs/a/ONE.md, b/TWO.md` |

   The same probe confirmed the finding itself: every defect row of its table reproduces, and every case step 4 adds, with every case the suite already holds for this function, gives the expected value under the new code.
   **Fix:** in `finding_1.md` step 3, end the added sentence at *"and a `(…)` note after a path is dropped."*, and add to *"Deliberately not covered"*: *"Text on a path's own line with no `;`, `+` or note to separate it: it stays part of that path."*

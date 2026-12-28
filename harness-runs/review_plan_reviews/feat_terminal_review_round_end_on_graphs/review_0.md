# Review plan meta-review — iteration 0

## Should Fix
1. **The replacement text is not true of the example's profile** — refers to review finding #2 (`finding_2.md`).
   The fix writes "The run-summary writer `run-summary.sh` is listed too" into both files. In `examples/notes-app/.claude/settings.autonomous.json` the script appears only in that `_README` line: no `allow` row names it. `examples/notes-app/README.md` records this gap: "so the line names `scripts/run-summary.sh` while `allow` does not carry it yet". That README also logs re-renders of this file, though the latest one (`c93786884`) added no entry. The finding mentions neither fact. The gap is older than this branch and the sentence gives no step to follow, so this is not a Must Fix.
   Confirmed by reading and searching the two files; no render was run.
   **Fix:** in `finding_2.md`, say that the example's `allow` list does not carry the script yet, that its text still follows the template because the file is a rendering of it, and that the README's note on the gap stays true. Optionally add one sentence to that README's re-render record.

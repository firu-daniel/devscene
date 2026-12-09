# cli review — 1. The run driver leaves the gate round running on STOP and the kill switch; only PAUSE ends it — iteration 0

## Nice to Have
1. **Re-wrap the joined comment line in `ENDING A ROUND.`** — `cli/templates/scripts/launch-sandboxed-gates.sh` (`# ENDING A ROUND.` paragraph) — "# to its caller. A session or driver failure leaves the detached round running, and G.0 on resume"
   Deleting "STOP and the kill switch leave a round running." joined two comment lines into one 97-character line, while the rest of the paragraph is wrapped near 78 columns. Similarly the `Used by` parenthetical now breaks as "(ENDING A" / "# ROUND)." even though "ROUND)." fits on the line above. The wording matches the plan. Only the line breaks are off.
   **Fix:** Re-wrap the tail of the paragraph to the surrounding width, for example `# to its caller. A session or driver failure leaves the detached round` / `# running, and G.0 on resume reuses its verdict or waits on it.`, and put `(ENDING A ROUND).` on the `which launches through it …` line if it fits.

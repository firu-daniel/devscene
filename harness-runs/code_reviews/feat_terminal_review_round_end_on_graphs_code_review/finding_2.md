### 2. The shipped permission profile still says a terminal session runs `run-summary.sh`

**File:** `cli/templates/claude/settings.autonomous.json` (`_README`, the entry that opens "THE OUTER-LOOP SCRIPTS AN AGENT RUNS ARE LISTED THE SAME WAYS") — "the session of a flow typed in a terminal runs three of them"; and its rendered copy `examples/notes-app/.claude/settings.autonomous.json`, same entry

The `_README` text tells an adopter that the session of a flow typed in a terminal runs three scripts, "the run-summary writer `run-summary.sh`" among them. After this branch no session runs it: the flow host calls it on every route. The branch corrected the same fact in `cli/src/generators/outerLoopScripts.ts`, `cli/templates/scripts/README.md` and the script's own header, but not here. The story's scope register gives the template `no-change` (row 17), and the second plan review noted that this does not hold for this sentence.

The script stays listed in the profile, as the comment in `outerLoopScripts.ts` explains, so the text should say so in the way it already does for the gate launcher.

`examples/notes-app/.claude/settings.autonomous.json` is one of that example's live files, re-rendered whenever the template changes (`.claude/context/conventions.md` → `## Documents of record`), so it takes the same edit.

**Fix:** in both files, make these two replacements inside that one `_README` entry. Change no permission entry and nothing else.

1. Replace

   ```
   the session of a flow typed in a terminal runs three of them, the flow walker `flow-walker.sh`, the run-summary writer `run-summary.sh` and the test-suite runner `run-test-suite.sh`.
   ```

   with

   ```
   the session of a flow typed in a terminal runs two of them, the flow walker `flow-walker.sh` and the test-suite runner `run-test-suite.sh`. The run-summary writer `run-summary.sh` is listed too, though only the flow host runs it.
   ```

2. In the sentence that follows, replace

   ```
   The gate launcher `launch-sandboxed-gates.sh` is listed too, though only the run driver issues it
   ```

   with

   ```
   So is the gate launcher `launch-sandboxed-gates.sh`, though only the run driver issues it
   ```

**Verification:** `git grep -n "runs three of them" -- cli examples` prints nothing, and both files still parse as JSON.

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

## Disposition

**Cause:** tool-layer guard refused the write to examples/notes-app/.claude/settings.autonomous.json; the cli/templates text is changed, the example's copy is not

- **(a) Attempted:** both replacements of the Fix, as one `Edit`, twice, at `examples/notes-app/.claude/settings.autonomous.json`. The file is unchanged, so `git grep -n "runs three of them" -- cli examples` still prints its line. `cli/templates/claude/settings.autonomous.json` already carried both replacements in the working tree when the `general` layer started.
- **(b) Refusal, the same both times:** "Permission to use Edit has been denied because Claude Code is running in don't ask mode."
- **(c) Why no permission entry lifts it:** the target is under a `.claude/` directory, and the tool layer's guard on `.claude/**` writes is evaluated ahead of the profile's `allow` list.
  - Read: `.claude/settings.json`, whose only `allow` entry is `Bash(bash scripts/task-offer-check.sh)`; and `cli/templates/claude/settings.autonomous.json`, the template of the run's profile, which allows `Edit` on the whole repository root and on its sibling run copies, and sets `dontAsk`.
  - Not read: the run's own rendered profile. Reading it was refused too, so that it carries the template's `Edit` entries is inferred, not checked.
- **(d) Remedy for an operator:** from the root of a checkout of this branch, in your own terminal, run the command below, then commit the file. It stops without writing unless the old text is there exactly once. The command was not itself run.

  ```
  python3 - <<'EOF'
  from pathlib import Path
  p = Path("examples/notes-app/.claude/settings.autonomous.json")
  old = "runs three of them, the flow walker `flow-walker.sh`, the run-summary writer `run-summary.sh` and the test-suite runner `run-test-suite.sh`. The gate launcher `launch-sandboxed-gates.sh` is listed too, though only the run driver issues it"
  new = "runs two of them, the flow walker `flow-walker.sh` and the test-suite runner `run-test-suite.sh`. The run-summary writer `run-summary.sh` is listed too, though only the flow host runs it. So is the gate launcher `launch-sandboxed-gates.sh`, though only the run driver issues it"
  text = p.read_bytes().decode("utf-8")
  assert text.count(old) == 1
  p.write_bytes(text.replace(old, new).encode("utf-8"))
  EOF
  ```

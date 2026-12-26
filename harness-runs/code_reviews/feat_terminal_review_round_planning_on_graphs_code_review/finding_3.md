### 3. Two shipped texts still count the screen's script among those a session runs

**File:**
- `cli/templates/scripts/README.md` — "**Four of them are run by the orchestrating session:**"
- `cli/templates/claude/settings.autonomous.json` — "the session of a flow typed in a terminal runs four of them"
- `examples/notes-app/.claude/settings.autonomous.json` — the same sentence, in the live rendered copy

Since this branch, no session runs `prompt-injection-screen.sh`: the flow host runs it in every autonomous flow, headless or typed. The branch says so in `cli/src/generators/outerLoopScripts.ts` ("Run by the flow host alone; no session's instructions issue it"), in the script's own header and in `docs/cli.md` §5. Two texts an adopter receives were left behind:

- `cli/templates/scripts/README.md` now contradicts itself. Its list opens with "Four of them are run by the orchestrating session", and the fourth item, the screen's script, ends with "the flow host runs the main checkout's copy".
- The comment in the permission profile names the screen as one of four scripts that the session of a flow typed in a terminal runs.

Both only describe the tool, and no step fails because of them. The script's `allow` entries stay as they are: `agentInvocable` was kept `true` on purpose, so that the generated profile does not change.

**Fix:**

1. `cli/templates/scripts/README.md`:
   - Replace `**Four of them are run by the orchestrating session:**` with `**Three of them are run by the orchestrating session:**`.
   - Replace ``once that round has finished; `prompt-injection-screen.sh` screens the input files`` with ``once that round has finished. **One of them is run by the flow host alone:** `prompt-injection-screen.sh` screens the input files``.

2. `cli/templates/claude/settings.autonomous.json` and `examples/notes-app/.claude/settings.autonomous.json`, the same replacement in both. Replace:

   ```
   runs four of them, the flow walker `flow-walker.sh`, the run-summary writer `run-summary.sh`, the prompt-injection screen `prompt-injection-screen.sh` and the test-suite runner `run-test-suite.sh`. The gate launcher `launch-sandboxed-gates.sh` is listed too, though only the run driver issues it.
   ```

   with:

   ```
   runs three of them, the flow walker `flow-walker.sh`, the run-summary writer `run-summary.sh` and the test-suite runner `run-test-suite.sh`. The gate launcher `launch-sandboxed-gates.sh` is listed too, though only the run driver issues it, and so is the prompt-injection screen `prompt-injection-screen.sh`, though only the flow host issues it.
   ```

   Change nothing else in either file. The text is inside one JSON string, and the replacement holds no character that needs escaping.

## Disposition

**Cause:** tool-layer guard refused the write to examples/notes-app/.claude/settings.autonomous.json; the two cli/templates texts are changed, the example's copy is not

- **(a) Attempted:** the replacement of Fix step 2, with the `Edit` tool, twice, at `examples/notes-app/.claude/settings.autonomous.json`. The file is unchanged. The `general` layer owns only this file of the finding; the two files under `cli/templates/` already carried their replacements in the working tree when this layer started.
- **(b) Refusal, the same both times:** "Permission to use Edit has been denied because Claude Code is running in don't ask mode."
- **(c) Why no permission entry lifts it:** the target is under a `.claude/` directory, and the tool layer's guard on `.claude/**` writes is evaluated ahead of the profile's `allow` list; `docs/sandbox-verification.md` → `## 6. The unresolved points, settled or not` records a `.claude/**` write under `dontAsk` as refused.
  - Read: `.claude/settings.json`, whose only `allow` entry is `Bash(bash scripts/task-offer-check.sh)`; and `cli/templates/claude/settings.autonomous.json`, the template of the run's profile, which allows `Edit` on the whole repository root and on its sibling run copies, and sets `dontAsk`.
  - Not read: the run's own rendered profile. Reading it was refused too, so that it carries the template's `Edit` entries is inferred, not checked.
- **(d) Remedy for an operator:** from the root of a checkout of this branch, in your own terminal, run the command below, then commit the file. It stops without writing unless the old text is there exactly once.

  ```
  python3 - <<'EOF'
  from pathlib import Path
  p = Path("examples/notes-app/.claude/settings.autonomous.json")
  old = "runs four of them, the flow walker `flow-walker.sh`, the run-summary writer `run-summary.sh`, the prompt-injection screen `prompt-injection-screen.sh` and the test-suite runner `run-test-suite.sh`. The gate launcher `launch-sandboxed-gates.sh` is listed too, though only the run driver issues it."
  new = "runs three of them, the flow walker `flow-walker.sh`, the run-summary writer `run-summary.sh` and the test-suite runner `run-test-suite.sh`. The gate launcher `launch-sandboxed-gates.sh` is listed too, though only the run driver issues it, and so is the prompt-injection screen `prompt-injection-screen.sh`, though only the flow host issues it."
  text = p.read_bytes().decode("utf-8")
  assert text.count(old) == 1
  p.write_bytes(text.replace(old, new).encode("utf-8"))
  EOF
  ```

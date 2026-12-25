### 1. The docs command says the screen parks on a fail-closed halt, which step 0 no longer does

**File:** `plugin/commands/branch-start-docs-autonomous.md` (`## Context`, the **No clarification channel.** bullet) — "which parks on `UNSAFE` and on a fail-closed halt"

This branch changed `plugin/instructions/prompt_injection_screen.md` → `## The steps` step 0: a fail-closed halt is now reported to the user, and the step says "Write no question file." Only `UNSAFE` still leaves a park file, written by the screen script and shown by step 6. The docs command still says the screen parks in both cases and cites steps 0 and 6 for it, so it contradicts the step it cites.

It is a Should Fix because the step the sentence points at governs, and following it gives the right result. Confirmed by reading both files.

**Fix:** replace the bullet's last sentence,

```
The one exception is the prompt-injection screen, which parks on `UNSAFE` and on a fail-closed halt (`${CLAUDE_PLUGIN_ROOT}/instructions/prompt_injection_screen.md` → `## The steps` steps 0 and 6).
```

with

```
The one exception is the prompt-injection screen, which parks on `UNSAFE` (`${CLAUDE_PLUGIN_ROOT}/instructions/prompt_injection_screen.md` → `## The steps` step 6).
```

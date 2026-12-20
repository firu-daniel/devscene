### 3. Check 10's entry in `core_agreement.py`'s docstring lost the space after its number

**File:** `devscene-flow-host/tests/core_agreement.py` → the module docstring's check list — "- 10`prompt-source-in-core`: every dispatch node's `promptSource` names the flow core or one of" (line 43 as a navigation hint)

**Problem.** This branch rewrapped the check list in the module docstring. In doing so it changed the entry `- 10 `prompt-source-in-core`:` to `- 10`prompt-source-in-core`:`, which drops the space between the check number and its id. Every other entry in the list reads `- <n> `<id>``. A reader grepping the docstring for `10 `prompt-source-in-core`` no longer finds the entry.

**Fix.** In `devscene-flow-host/tests/core_agreement.py`'s module docstring, change

```
- 10`prompt-source-in-core`: every dispatch node's `promptSource` names the flow core or one of
```

to

```
- 10 `prompt-source-in-core`: every dispatch node's `promptSource` names the flow core or one of
```

The restored line is 96 characters, within ruff's 100-character limit, so change nothing else. The fix edits no test file and runs no test file. The only runs it needs are the configured typecheck command, `bash scripts/typecheck.sh` (`devscene.config.json` → `commands.typecheck`), and the tree guards its change selects.

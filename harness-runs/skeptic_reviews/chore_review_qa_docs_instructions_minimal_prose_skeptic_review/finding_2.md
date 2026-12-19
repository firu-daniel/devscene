### 2. The table of code that cites the screen's steps by number leaves out two citations

**File:** `docs/instruction-files.md` → `## 8. The prompt-injection screen` — "**Never renumber the steps.** Code cites them by number, in these files under `devscene-flow-host/src/devscene_flow_host/`:"

The branch added this table. It lists four files with one step each. Two citations of `plugin/instructions/prompt_injection_screen.md` by step number are missing:

- `host/setup_run.py` is not in the table. Its module docstring says "the screen's step-0 fail-closed halt (`plugin/instructions/prompt_injection_screen.md`)".
- `host/screen_calls.py` is listed for step 0 only. Its module docstring also says "`verdict_file_path` the verdict file of the plugin's step 3".

A maintainer who changes step 0 or step 3 and follows the table leaves both docstrings pointing at the wrong step. No step fails today, so this is a Should Fix.

This is net-new. The code review's finding 2 covers the module's citer list in section 1, and leaves the host modules out because it takes this table to be complete.

**Proof:** a search for `step 0` to `step 6`, with a space or a hyphen, over `devscene-flow-host/src/devscene_flow_host/` gives six citations of this module: the four in the table and the two above. The other hits name steps of other documents or of the module itself.

**Fix:** in that section of `docs/instruction-files.md`, replace the table with:

```markdown
| File | Step |
|---|---|
| `host/screen_calls.py` | 0 and 3 |
| `host/setup_run.py` | 0 |
| `host/screen_dispatch.py` | 3 |
| `records/worktree_status.py` | 4 |
| `host/screen_record.py` | 5 |
```

Change none of the Python files.

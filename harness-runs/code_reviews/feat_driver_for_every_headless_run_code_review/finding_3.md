### 3. The executor's docstring still names the pilot and a retired script

**File:** `devscene-flow-host/src/devscene_flow_host/host/claude_executor.py` (module docstring, "Deliberately not covered") — "The pilot passes it for"

The docstring says the pilot passes `--add-dir <plugin_dir>` for every node, and cites `cli/templates/scripts/lib/planning-node-lib.sh` → `pnl_agent_flags` and `PD_PLUGIN_DIR_ADDED`. That script no longer exists in the tree. This branch corrected the same statement in `devscene-flow-host/README.md` (the `session_args` row), which now cites `host/agent_flags.py` → `session_args`, but left the docstring it describes. The two now disagree.

It is a code comment, so it is a Should Fix.

**Fix:** replace the bullet with:

```
- The per-agent MCP flags and the shared session flags: the host's input. The shared flags
  include `--add-dir <plugin_dir>`, which the executor does not add. The driver passes it for
  every node (`host/agent_flags.py` → `session_args`) unless its shared vector already carries
  it (`plugin_dir_added`).
```

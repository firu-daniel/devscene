### Task 3 — Document the driver-written `graph-hash:` ledger line and the run driver's name

**Goal:** State the new `## Run mode` block line where the ledger's shape is owned, and update the planning core's note on the script-driven path to the new driver. The line is `- graph-hash: sha256:<64 lowercase hex>`. Both must be in place before the flow-host tasks implement them.

**The contract this task states, which Tasks 5, 7 and 14 implement or cite:**
- **The line:** `- graph-hash: sha256:<64 lowercase hex>`, inside the `## Run mode` block, carrying no checkbox.
- **Who writes it:** the run driver alone. It writes the line at the first drive of a ledger that has none, and rewrites it when a person answers `continue` to a graph-change park. The fork's create path never lays it down, and a resume never rewrites it.
- **What it covers:** the canonical-JSON digest of every graph of the engine's phase table. Today that is `task_plan_writing.graph.json`.
- **Commit point:** it is committed through `commit-on-branch.sh --artifact graph-hash`, Task 2's kind.
- **No line yet:** a ledger without the line has not been driven yet. Every existing reader ignores the line: §1.7's first-`[ ]` scan reads no line without a checkbox, the run-mode readers key on `skipped:`, `ignored:`, `phases:` and `remote-skipped:`, and §1.8 compares only the `phases:` line.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, the **The `## Run mode` block** paragraph.
- `plugin/instructions/task_plan_writing_instructions_core.md` → the opening paragraph that begins *"On the opt-in script-driven planning path no session reads this file"*.

**Work:**

- [ ] `autonomous_pause_and_ledger.md` → **The `## Run mode` block** paragraph: add the `graph-hash:` line with the contract above, in this file's register, as one or two sentences after the `remote-skipped:` discussion.
  - Do not add the line to either fenced template. The fork lays the templates down verbatim and never writes this line.
  - Name the writer as `devscene-run-driver`, with the commit kind `--artifact graph-hash`. Cite `devscene-flow-host/src/devscene_flow_host/host/graph_change.py` repo-relative, as the citation rule requires for a file outside the plugin.
- [ ] `task_plan_writing_instructions_core.md` → opening paragraph: rename the driver to the run driver, `devscene-run-driver`, which walks the `task_plan_writing` row of its phase table.
  - Replace the clause *"and takes `## Setup (once per session)` step 4's `MAX_TOTAL_DISPATCHES` as its cap"* with the driver setting no session-wide dispatch cap: each loop keeps its own `iteration` cap.
  - Remove `the ## Setup (once per session) heading and its MAX_TOTAL_DISPATCHES = line` from the list of wire text the driver reads. The heading stays wire text where `core_agreement`'s checks locate step 4 (`devscene-flow-host/tests/core_agreement.py` → `_SETUP_HEADING`, `_STEP4_PHRASE`), so keep a sentence naming that reader.
  - Leave step 4's `MAX_TOTAL_DISPATCHES = 40` itself unchanged: it still binds the planning sessions.

**Verification:**

- The two edited passages say the same thing as the contract above. Grep both files for `devscene-planning-driver` and find none.
- `grep -n 'graph-hash' plugin/instructions/autonomous_pause_and_ledger.md` shows the line documented once, outside both fenced templates.
- No plugin file outside these two quotes the new line. A second statement of it would be a second owner: `.claude/context/plugin.md` → *"Each rule is stated once."*

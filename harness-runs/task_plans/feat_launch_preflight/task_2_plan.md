### Task 2 — State that the recorded graph hash covers the setup graph

**Goal:** Correct the ledger contract's statement of which graphs the `- graph-hash:` line digests. From this branch on, the run driver hashes every graph of the engine's setup table together with its phase table, so the digest covers `task_setup.graph.json` as well as `task_plan_writing.graph.json`.

**Depends on:** Task 1, which ships `cli/templates/scripts/flows/task_setup.graph.json`. Which graphs the driver hashes is Task 8's change, `run_driver.py` → `table_graph_files(flows, setup + table)`. This task only states it.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md` — the `- graph-hash:` paragraph of the `## Run mode` block description.

**Work:**

- [ ] Replace "the canonical-JSON digest of every graph of the run driver's phase table (today `task_plan_writing.graph.json`)" with "the canonical-JSON digest of every graph of the run driver's setup and phase tables (today `task_setup.graph.json` and `task_plan_writing.graph.json`)". Leave the rest of the paragraph unchanged: who writes the line, when, and through which commit.

**Verification:**

- `git grep -n 'graph-hash' -- plugin/` shows no remaining statement that the digest covers only the phase table.
- `claude plugin validate --strict plugin` passes. The edit changes prose only, with no frontmatter (`.claude/context/plugin.md` → `## Verifying a change in this layer`).
  - **Deviations from plan:** `claude plugin validate --strict plugin` was not run here: the call was refused by the permission layer ("Permission to use Bash has been denied because Claude Code is running in don't ask mode"). It is gate `1a plugin manifest` in `scripts/run-gates.sh`, which `commands.test` (`bash scripts/test.sh`) invokes, so it is deferred to the Run gates phase. The claim currently rests on the edit being a prose change inside one paragraph, with no frontmatter or manifest touched.

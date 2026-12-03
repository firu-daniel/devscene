### Task 9 — Record the setup screen in `docs/` and sync the self-adopted setup graph

**Goal:** Record the decisions this branch made where the project keeps its decisions of record. Correct the watcher document's description of the setup graph and of who runs the screen script. Bring this repository's own self-adopted copy of the setup graph level with the template.

**Depends on:** Tasks 1–8. This catch-all task documents what they built and changes none of it.

- **Task 1** owns the graph template `cli/templates/scripts/flows/task_setup.graph.json`. Its nodes are `check_task_prompt`, `screen_plan`, `screen_park`, `screen_review`, `screen_verdict`, `record_screened`, `commit_screened`, `commit_rescreened` and `setup_done`, with the interrupt bindings `<ask>` and `<screen_park>`.
- **Tasks 3–7** built the host side named in the story index `## Context`.

### Targets

- `scripts/flows/task_setup.graph.json`: the self-adopted copy
- `docs/flow-graph-walker.md`
- `docs/watcher.md`

**Work:**

- [ ] **`scripts/flows/task_setup.graph.json`.** Replace it with a byte-identical copy of `cli/templates/scripts/flows/task_setup.graph.json` as Task 1 left it.
- [ ] **`docs/flow-graph-walker.md` → `### The setup row runs first`.** Add a dated **Changed** entry, `**Changed <date> (`feat_setup_screen`).**` with the date it lands, after the section's **Cost.** paragraph. It records each decision of the story index `## Context` as a decision with its reason, and states its cost:
  - the fixed cycle and why no GraphScene feature was built;
  - the host writing the reply that the script reads;
  - the in-memory target and pair, with their `absent` fallbacks;
  - the two interrupt bindings and the check-before-write in `screen_park`;
  - `P0` left unowned, with check 15 unchanged;
  - the gate kept after the setup rows;
  - the session's own screen kept on this branch;
  - pins and the watcher reset still deferred, because the setup walk restarts at its start;
  - the settled commit advice.

  **Cost:** each launch screens up to three times while the session stays: the setup session, the driver, then the engine session. The driver's `plan` normally finds everything recorded and dispatches nothing. A crash between a verdict and its ledger write costs one re-screen.
- [ ] **`docs/watcher.md`.**
  - In the `flows/task_setup.graph.json` row, replace *"its one function node, `check_task_prompt`, which routes a present task prompt to the terminal node `setup_done` and a missing one to a park"* with the preflight node, then the prompt-injection screen's nodes and its one reviewer dispatch, then the passed-edit commit.
  - In the `prompt-injection-screen.sh` row's caller cell, add the run driver's setup row beside the orchestrating session, both through the main checkout's copy.
  - In **The sequence: three sessions in one launch subshell.**, extend *"the preflight the setup session also runs"* to the preflight **and the prompt-injection screen** the setup session also runs. Add that the driver's own screen park, or its halt, can arise only for a file that changed after the setup session.

**Verification:**

- `cmp scripts/flows/task_setup.graph.json cli/templates/scripts/flows/task_setup.graph.json` exits 0.
- `grep -n "its one function node" docs/watcher.md` finds nothing.
- `grep -n "feat_setup_screen" docs/flow-graph-walker.md` finds the new **Changed** entry inside `### The setup row runs first`.
- **Scope register re-check.** Re-run the story index's two `## Scope register` derivation commands. Every path they print is a row of the register, and every `change` row owned by Tasks 1, 2, 8 or 9 reads as the register says.

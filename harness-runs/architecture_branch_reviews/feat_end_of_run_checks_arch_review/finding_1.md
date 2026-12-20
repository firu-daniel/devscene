### 1. Declare the Python copy of the workflows directory in its owner's mirror list

**Site:** `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py` → `WORKFLOWS_DIRECTORY: Final = ".github/workflows"` and the comment above it; `cli/src/remote/githubActions.ts` → the module header's paragraph opening "**Shell and YAML mirrors that must agree byte for byte.**"

**Problem.** `cli/src/remote/githubActions.ts` owns this name as `WORKFLOWS_DIR`. Its header lists every copy outside the compiler and says "a rename here is an edit to each of them". The branch adds a new copy in Python, and the header does not list it. The comment on the copy names `cli/templates/scripts/lib/harness-run-lib.sh` → `HR_REMOTE_WORKFLOWS_DIR` as its source, which is itself a mirror and not the owner.

**Rule.** `.claude/context/cli.md` → `## How a module in this layer is written`: every remote-execution name, workflow paths included, belongs to `cli/src/remote/githubActions.ts`, and a copy outside the compiler "is permitted only where that module's header declares it as a mirror". `.claude/context/conventions.md` → `## Configuration is the source of truth, and it is read at run time` adds that "a mirror the owning header does not declare is a defect".

**Why Should Fix.** The value is correct today, so no step gives a wrong result. Only a later change to the constant would miss the copy.

**Fix.**

- [ ] In `cli/src/remote/githubActions.ts`, extend the mirrors paragraph with `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py`, which mirrors `WORKFLOWS_DIR` as `WORKFLOWS_DIRECTORY`, for the end-of-run step's put-back of workflow files. Change the paragraph's opening words to "Shell, YAML and Python mirrors", since the list then holds a Python one. Change no code.
- [ ] In `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py`, make the comment above `WORKFLOWS_DIRECTORY` name the owner: `cli/src/remote/githubActions.ts` → `WORKFLOWS_DIR`. Keep the value.

**Deviations from plan:**

- The `cli` dispatch made only the first sub-step. The second edits a file under `devscene-flow-host/`, outside that dispatch's path scope, and is left for the `devscene-flow-host` layer. The `devscene-flow-host` dispatch then made it.
- The reworded paragraph opening leaves `.claude/context/cli.md` → `## How a module in this layer is written` quoting the old one (**Shell and YAML mirrors that must agree byte for byte.**) and permitting only "a shell or YAML copy". That file belongs to the `general` layer, so the `cli` dispatch did not edit it.

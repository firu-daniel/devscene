### Task 18 — Update this repository's own copies and its maintainer notes

**Goal:** Bring this repository's self-adopted copies, its graph validation and its tree guards in line, and correct the notes for whoever edits the instruction files.

**Depends on:** Tasks 1 and 14, whose files under `cli/templates/` are copied here; Task 16, which deleted `plugin/instructions/plan_orchestration_instructions_autonomous.md`.

### Targets

- `scripts/flow-walker.sh`, `scripts/flows/task_interactive_tests.graph.json`, `scripts/flows/task_interactive_test_fixes.graph.json` (new)
- `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md`, `harness-runs/scratch/README.md`
- `package.json`
- `devscene.config.json`
- `docs/instruction-files.md`

**Work:**

- [ ] Copy the three files under `scripts/` byte for byte from `cli/templates/scripts/`. Make in the three READMEs the changes their templates under `cli/templates/state-dir/` got.
- [ ] `package.json`: add the new graph to `validate:graphscene-schema`, right after `task_interactive_tests.graph.json`.
- [ ] `devscene.config.json` → `treeGuards`: the entry of `test/workflow-park-point-corpus.test.mjs` that covers the deleted file covers `plugin/instructions/task_plan_writing_instructions_autonomous.md` instead.
- [ ] `docs/instruction-files.md`, the lists: take the deleted file out of every list of citers and of files that declare bindings, and out of the notes that name it. The rule that a session's commit is a commit point now names the user-review fixes fork's own statements, since that fork's session is the only one of an autonomous flow that commits.
- [ ] `docs/instruction-files.md`, the text: `## 2. The mode contract` and the notes on the ledger, the terminal walk and the observations say that the flow host makes the fixes of a task run's failed rounds, that its session orchestrates nothing, that no task run prints `next:` or `findings:`, and that `SESSION_OBSERVATIONS` is only read, for notes an earlier version's session left. Say who still runs the core's Phase E and row `E.3` as steps: the semi-autonomous fork, and both forks of the user-review fixes core.

**Verification:**

- `package.json` parses as JSON, and `validate:graphscene-schema` names every graph file under `cli/templates/scripts/flows/`.
- `git diff --no-index` prints nothing for each of the three files under `scripts/` against its template.
- `git grep -n "plan_orchestration_instructions_autonomous" -- docs/instruction-files.md devscene.config.json` prints nothing.

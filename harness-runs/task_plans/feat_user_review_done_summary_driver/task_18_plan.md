### Task 18 — Validate the new graph, and say in the config descriptions that the driver finishes a round

**Goal:** Put the round's completion graph under the schema gate every shipped graph passes, and make the configuration's descriptions say that the run driver finishes a round, that such a round gets the end-of-run checks, and when an engine session still takes over.

**Depends on:**

- Task 1, the graph `cli/templates/scripts/flows/user_review_run_complete.graph.json`.
- Task 3, whose `cli/src/config/model.ts` doc comment carries the same facts in the same order: after the digest, the completion check and the round's section committed with the round's `R5` tick, or `R5` ticked alone with the cause logged when the section could not be written or committed; then the configured `endOfRunChecks`; an engine session at the round's docs entry when that is open, finishing the round without those checks.
- Task 12, which makes the driver run the checks for a round.

**Where this task stops.** The watcher, remote-execution and instruction-file documents are Task 19's, the decision record Task 20's. This is the catch-all layer's task: its implementer reads every configured layer's conventions document.

### Targets

- `package.json`
- `docs/development.md`
- `schemas/README.md`
- `schemas/devscene.config.schema.json`
- `docs/config.md`

**Work:**

- [ ] **The gate.** `package.json` → `validate:graphscene-schema` gains `-d cli/templates/scripts/flows/user_review_run_complete.graph.json` directly after the round digest graph's `-d`. `docs/development.md` → the legs `3g` / `3h` paragraph, and `schemas/README.md` → the sentence listing the harness's graphs, each gain *"the graph that checks a user-review round complete and commits its section of the run summary `cli/templates/scripts/flows/user_review_run_complete.graph.json`"* directly after the round digest graph, the closing *"and"* moved where the list ends there.
- [ ] **The schema's description.** In `scriptDrivenPlanning`'s `description`, after the clause ending *"when the write or commit failed"*, add *"; then it runs the round's completion check, a failed one parking the round, and commits the round's section of the run summary with the round's R5 tick, or ticks R5 alone with the cause logged when the section could not be written or committed; then it applies the configured endOfRunChecks, and no engine session starts"*. The next sentence reads: *"An engine session takes over instead at the round's docs entry when that is open, and runs the round's whole Run gates where the gate launcher answers in-session; it then finishes the round, without the endOfRunChecks."* The description carries no backticks.
- [ ] **`docs/config.md` → the `execution.scriptDrivenPlanning` row**, the same edits in the same words, ids in backticks as the row spells them; *"The `endOfRunChecks` do not apply to a round."* goes, and the row's closing sentence on the run-complete step names a round's completion step too.
- [ ] **`docs/config.md` → the end-of-run checks.** In the `endOfRunChecks` row, *"Only a task run the run driver finishes applies them"* becomes a task run or a user-review round the run driver finishes. In **What an `endOfRunChecks` entry's scripts must do.**, the same runs get them with `execution.scriptDrivenPlanning` on, and a run or round an engine session finishes, a supervised or semi-autonomous user-review flow and a docs catalog run do not.
- [ ] **`docs/config.md` → how a round's park is answered.** Directly after the paragraph that follows the list of parks (*"Any answer runs the checks again …"*), add one paragraph for a user-review round, stating each remedy for its own park only:
  - **A check that still fails.** On a local round, a correction to the files it reports may be left uncommitted in the run's working copy or committed there; either is taken. Two kinds of file must be committed by hand: one under the repository root's `.github/workflows/`, which is also pushed, because the next launch puts an uncommitted change to it back to what the branch holds; and one under a git filter driver, because no run can commit it. For a GitHub job, every correction is committed and pushed to the branch, because the job starts from a new checkout.
  - **Fixes that cannot be committed.** The cause is cleared as the question says.
  - **A script that cannot be run, or a check list that cannot be read.** It is repaired as the question says, never in the run's working copy, whose copy is not used.
  - **Any other uncommitted edit.** While a fix is unfinished, one made in a local round's working copy is committed with the fix, with the same two exceptions: a workflow file is put back, and a file under a filter driver is not committed.

**Verification:**

- `jq empty package.json` and `jq empty schemas/devscene.config.schema.json` exit zero.
- `git grep -n -e "do not apply to a round" -e "at its last entry" -- docs/config.md schemas/devscene.config.schema.json` prints nothing.
- `git grep -l "user_review_run_complete.graph.json" -- package.json docs/development.md schemas/README.md` prints all three files.
- The round's paragraph in `docs/config.md` agrees, park by park, with the questions `still_failing.md`, `not_committed.md` and `not_run.md` under `devscene-flow-host/src/devscene_flow_host/host/end_of_run_templates/`, and nowhere says that an uncommitted correction to a workflow file or to a file under a filter driver is taken.

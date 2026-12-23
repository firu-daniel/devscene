### Task 21 — Correct the watcher, remote-execution and instruction-file documents

**Goal:** The three operator and maintainer documents say that the driver runs a round's docs phase, what a launch does with files a stopped docs step left, and when an engine session still takes over.

**Depends on:** Task 11, the docs row, the fifth of the user-review engine's phase table, narration `[rounddocs-drive] `; Task 13, the working tree check's window; Tasks 14 to 17, the suites named: `test_user_review_docs_drive.py`, `test_user_review_docs_earlier_sections_drive.py`, `test_user_review_docs_failures_drive.py` and `test_user_review_docs_interruptions.py`; Task 7, `host/open_docs_step.py`.

### Targets

- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/instruction-files.md`

**Work:**

- [ ] `watcher.md`, the table of shipped files: a row for `flows/user_review_docs_survey.graph.json` before the branch-statistics graph's, in that row's form, saying which nodes dispatch `docs-writer` and `docs-reviewer` and which commits it makes. The ordinals *"fifth phase row"* and on, in the rows of the round's later graphs, each move by one.
- [ ] `watcher.md`, the round's sequence: a step between the Run gates and the branch statistics that says what the driver does, that a failure is logged and never parks the round, that a launch does not park on a document, a target list or a docs record an unfinished docs step left modified, so commit an edit of your own to those files first, and that it hands off at `R5d` only for a committed list it cannot read or a docs phase it found off. Renumber the later steps and every *"step 9"*-style reference to them. The first step's list of what the check leaves out gains the docs step's files, with `RG` ticked and `R5d` open. The statistics step loses its *"unless `R5d` is open"* and its hand-off. The engine-session step names the two cases for `R5d`. The closing paragraph's list of suites gains the four above. Its list of decision sections is Task 22's to extend, with the section it writes.
- [ ] `remote-execution.md` → **The walker state.**: a round's docs walk, under `user_review_docs_survey/`, in the list of walks, and the docs phase's progress record, under `docs_progress/`, in the list of records.
- [ ] `instruction-files.md`, the bullets on the docs phase's list: *"In the user-review engine the list alone holds the phase's progress, because that engine's ledger has no docs entry"* is no longer true, since `R5d` is that entry; the list holds each target's progress and `R5d` the phase's. The bullets that name both copies of the docs graph for a renamed heading or a changed route name both docs graphs.
- [ ] Same file, **With `execution.scriptDrivenPlanning` on, the run driver runs the round's D.1 …**: the driver runs the round's docs phase first, through `plugin/instructions/docs_phase_instructions.md`, so a change to that document's rules reaches a round through the same modules as a task run.

**Deviations from plan:**

- Two sentences the plan does not list also enumerated the driver's round steps without the docs phase, and now name it: `docs/watcher.md` → **Where it runs, by execution mode.** and `docs/remote-execution.md` → the paragraph opening *"A job takes script-driven planning on the same terms as a local run"*, whose *"only at an open entry the driver does not run"* now adds *"or had to leave open"*.
- The step also says a function that failed outright, or an `R5d` tick that did not land, parks: the graph's `<ask>` routes do so, and "never parks" alone would be wrong.
- **Assumption:** `docs/instruction-files.md` names a `scripts/flows/` copy of `user_review_docs_survey.graph.json`, which is not in the tree yet; Task 1 leaves that copy to the re-render after the merge. Reversible: a wording change.

**Verification:**

- `grep -n "R5d" docs/watcher.md` shows no sentence that hands a round to the engine session because `R5d` is open, without naming the two cases.
- Every step number `docs/watcher.md` refers to in the round's sequence points at the step it means.

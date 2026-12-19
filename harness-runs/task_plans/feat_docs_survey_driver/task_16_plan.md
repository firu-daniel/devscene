### Task 16 — Record the docs-survey row in the developer documents

**Goal:** Record the decisions behind the new row and correct the developer documents that say the driver hands off at `Dd` whenever the docs phase is on.

**Depends on:** Tasks 1 to 15. The facts to record, checked against the landed code:

- The `task` engine has twelve rows. The new one is `DOCS_SURVEY_PHASE`, the flow `task_docs_survey`, owning `Dd`, narrating `[docs-drive] `, between the Run gates and statistics rows.
- It dispatches one `docs-writer` session, or none when only listed paths changed.
- After a passing gate round the hand-off is `done`, or `Dd` when the row left it open (the committed list is the engine session's to continue, or the docs phase was found off), and `G` only on the launcher's `in-session`.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/development.md`
- `docs/config.md`
- `docs/instruction-files.md`

**Work:**

- [ ] `flow-graph-walker.md`: add `### Phase D — the docs survey row` after `### Phase D — the run-complete row`, dated 2026-12-19 (`feat_docs_survey_driver`), each decision with its reason:
  - the docs phase moves to the driver in two branches, and `feat_docs_phase_driver` covers writing, reviewing and committing the documents;
  - the skip rule is a fixed list, held equal to the instructions by a test, because a needless survey costs one session and a wrong skip loses documentation silently;
  - the list is written before the walk moves on, so an interrupted drive commits it without a second survey;
  - an empty survey's commit carries the tick, while a list with targets leaves `Dd` open for the engine session;
  - a failure is logged and ticked, and a refused list is put back or deleted;
  - a docs phase found off while `Dd` is open leaves `Dd` open, because a phase that never ran is never ticked;
  - a list holding only another run's section is left to the engine session, so the since-last-survey range has one implementation.

  Close with the new hand-off, saying it supersedes the one `### Phase D — the run-complete row` records, and a **Not yet run.** paragraph naming the suites that hold the behaviour. Leave the older dated entries unchanged.
- [ ] The same file: add a **Changed 2026-12-19** entry after each of the two entries of 2026-12-16 that state the table's rows ("eleven rows") and the ready test's entries ("any of the fifteen").
- [ ] `watcher.md`: in **When a launch takes it.** add `Dd`, `DOCS_ENTRY` and the docs-survey row; where it quotes the watcher's off reason, copy the new text of `PLANNING_DRIVER_OFF_REASON`; in **The sequence** make it twelve rows, add the row and its one session, and correct the sentence saying the engine session starts at `Dd` whenever `phases.docs` is on.
- [ ] `development.md`, the paragraph on legs `3g` and `3h`: add the docs-survey graph. `config.md`, the `execution.scriptDrivenPlanning` row: add the docs survey to Phase D's steps and correct "Phase D's docs entry when docs are on".
- [ ] `instruction-files.md` → `### The docs target list`: the format's reader is now `devscene-flow-host/src/devscene_flow_host/records/docs_targets.py`, with `devscene-flow-host/tests/test_docs_targets.py`, and its builder is `devscene-flow-host/src/devscene_flow_host/host/docs_target_list.py` over the templates in `host/docs_survey_templates/`, with `devscene-flow-host/tests/test_docs_target_list.py`. Add that a change to `### Paths that need no survey`, to the whole-branch commands or to `### The survey dispatch` also reaches `host/docs_survey.py` or `host/docs_survey_dispatch.py`.

**Verification:**

- `grep -n "eleven rows" docs/watcher.md` prints nothing.
- `grep -rn "devscene_run_report/records/docs_targets" docs/instruction-files.md` prints nothing.
- Every path, symbol and heading the new text names resolves in the tree.

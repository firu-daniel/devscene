# Review plan meta-review — iteration 0

## Must Fix
1. **The fix leaves the same defect in place when the phase stands at `switched_off`** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_terminal_task_docs_phase_on_graphs_skeptic_review/finding_1.md`.
   The finding itself holds: its probe was run again and gave the three results in its table. Its **Fix:** step 1 is incomplete. It says "`TICK_DOCS_SURVEY` and `SETTLE_DOCS_PHASE_OFF` (`host/docs_survey_step.py`): the row stays open", for `Dd` at `[x]` and at `[-]` alike. `settle_docs_phase_off` only ever marks `Dd` as `[-]` (`devscene-flow-host/src/devscene_flow_host/host/docs_phase_off.py` → `_settle`, through `skip_docs_phase`), so an `[x]` found while the walk stands there is the user's. With `phases.docs` back at `true`, `_settle` answers `PHASE_ON_OUTCOME`, the graph goes `switched_off` → `check` → `next`, and the next writer goes out. The walk is then saved at a `Dispatch`, the row reads as resolved, and the writer's return is dropped. The finding's own **Failure:** line covers this case: "while a question of the phase is open".

   Proof, run with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/meta_dd_tick_fix.py`. The probe patches step 1's rule over `engine_run._resolved` in memory and drives the suite's planted run:

   | The phase stopped at | Walk saved at | Agents after the tick | Documents uncommitted at the end |
   |---|---|---|---|
   | STOP while the reviewer of `guide` is out | `save` | none | `?? docs/guide.md` (as the fix intends) |
   | the question about the switched-off phase, `phases.docs` set back to `true`, `Dd` ticked `[x]`, answered | `switched_off` | the answer's screen, `write-setup` | ` M docs/setup.md` |

   Both end in `action: done`, `next: Ds`.
   **Class:** Wrong build
   **Failure:** If the implementer builds step 1's "`TICK_DOCS_SURVEY` and `SETTLE_DOCS_PHASE_OFF` …: the row stays open", then a user who sets `phases.docs` back to `true`, ticks `Dd` and answers the switched-off question still gets the next document's writer, whose return is dropped and whose document is left changed and uncommitted.
   **Fix:** in `finding_1.md`, split that bullet of step 1. `TICK_DOCS_SURVEY`: the row stays open. `SETTLE_DOCS_PHASE_OFF`: the row stays open only when `Dd` is `[-]`, the one mark that function makes; at `[x]` the row is resolved. In step 3, add a case to `devscene-flow-host/tests/test_terminal_docs_phase_users_changes.py` for the open switched-off question with `phases.docs` set back to `true` and `Dd` ticked `[x]`, asserting `next: Ds` and no docs agent after the tick. Add one to `devscene-flow-host/tests/test_engine_run.py` for a typed drive over a walk saved at `switched_off` with `Dd` at `[-]`, which still runs the row.

## Should Fix
1. **No clean-pass rationale for the `cli` and `plugin` layers** — refers to "Structure". File: `harness-runs/skeptic_reviews/feat_terminal_task_docs_phase_on_graphs_skeptic_review.md`.
   The diff touches both layers (`cli/templates/`, `plugin/commands/`, `plugin/docs/`, `plugin/instructions/`). The index names them as read, but gives no finding and no rationale drawn from `.claude/context/cli.md` or `.claude/context/plugin.md`. This is not a Must Fix, because reading the instruction and command changes and comparing the self-adopted copies of `flow-walker.sh` and `flow_progress/README.md` with their templates showed no missed defect, so no failure sentence can be completed.
   **Fix:** add one line per layer to the index's `## Context` saying what was checked against that layer's conventions document and that it is clean.

## Nice to Have
1. **Step 1 leaves one docstring sentence behind** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_terminal_task_docs_phase_on_graphs_skeptic_review/finding_1.md`.
   Step 1 updates only the `task` drive's paragraph of the `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` docstring. Step 6 of that docstring also says the docs-survey row is "unresolved on a saved `Call` too", which a typed drive will no longer follow at every node.
   **Fix:** have step 1 name that sentence as well.

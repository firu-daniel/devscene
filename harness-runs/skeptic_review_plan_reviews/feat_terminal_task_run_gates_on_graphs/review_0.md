# Review plan meta-review — iteration 0

## Should Fix
1. **The clean pass names nothing for the `cli` and `general` layers** — refers to "Structure". File: the index, `harness-runs/skeptic_reviews/feat_terminal_task_run_gates_on_graphs_skeptic_review.md` → `## Context`.
   The diff touches `cli/`, `docs/`, `scripts/` and `harness-runs/flow_progress/README.md`. The Context says the shipped script texts and the documentation were reviewed, but every check it lists as holding concerns the flow host's behaviour. No clean-pass statement is drawn from `.claude/context/cli.md`, or from `.claude/context/conventions.md` for the `general` files. This is not a Must Fix because no missed defect was found: `cmp` shows `flow-walker.sh`, `run-test-suite.sh` and the `flow_progress` README identical to their templates, and the diffs of the script headers, `cli/test/run-gates-park-answer.test.mjs`, `docs/instruction-files.md` and `docs/watcher.md` were read without finding one. The rest of the documentation diff was not checked here.
   **Fix:** add one sentence to the Context naming what was checked for each of the two layers, for example that the self-adopted copies match their templates.

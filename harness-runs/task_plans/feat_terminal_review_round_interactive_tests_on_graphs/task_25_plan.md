### Task 25 — Update this repository's own copies and its graph check

**Goal:** This checkout runs the new graph and carries the changed texts, and the schema check covers the graph.

**Depends on:** Task 1, the graph `cli/templates/scripts/flows/user_review_interactive_tests.graph.json`. Task 20, the changed `cli/templates/scripts/flow-walker.sh` and state-directory READMEs.

### Targets

- `scripts/flows/user_review_interactive_tests.graph.json` (new)
- `scripts/flow-walker.sh`
- `harness-runs/flow_progress/README.md`
- `harness-runs/improvement_observations/README.md`
- `harness-runs/scratch/README.md`
- `package.json`
- `docs/development.md`

**Work:**

- [ ] The graph and `flow-walker.sh` are byte copies of their templates, with the templates' file modes.
- [ ] The three READMEs take the changes Task 20 made to their templates. Where a copy already differs from its template, keep that difference. `harness-runs/` has no `qa_reviews/README.md`, so there is none to change.
- [ ] `package.json`: `validate:graphscene-schema` lists the new graph after `user_review_ui_test_plan.graph.json`.
- [ ] `docs/development.md`: the paragraph on Gate 3 that lists each graph the check validates names the new one.

**Verification:**

- `diff cli/templates/scripts/flow-walker.sh scripts/flow-walker.sh` and the same for the graph print nothing.
- Read in `package.json`: the `validate:graphscene-schema` line holds `-d cli/templates/scripts/flows/user_review_interactive_tests.graph.json` once, directly after the entry of `user_review_ui_test_plan.graph.json`.

**Deviations from plan:**

- The plan gives `scripts/flow-walker.sh` its template's file mode. The template is tracked `100644`; `cli/src/generators/outerLoopScripts.ts` → `OUTER_LOOP_SCRIPTS` has `init` write the script `0o755`, and every wrapper copy here is `100755`. Kept `100755`. The graph takes `100644`, which is both its template's mode and its table mode.

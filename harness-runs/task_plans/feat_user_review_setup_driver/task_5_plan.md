### Task 5 — Add the graph the run driver walks to start a user-review round

**Goal:** Ship `flows/user_review_setup.graph.json`, the start of a round as a graph, and register it so `init` copies it into an adopting repository.

**Where this task stops.** It adds data and its registration. The functions `check_review_file` and `check_tree`, and what `write_ledger` does for a round, are Task 8's. The engine row that walks the graph is Task 9's. The copy under `scripts/flows/` and the root `package.json` validate list are Task 15's.

### Targets

- `cli/templates/scripts/flows/user_review_setup.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] Create the graph from `cli/templates/scripts/flows/task_setup.graph.json`, same format and layout, with `flow` `user_review_setup` and its own `description`. The order is fixed: the review file, the round's ledger, the screen, then the working tree.
  - `check_review_file` replaces `check_task_prompt` as `start` and the one `entries` item, in the vocabulary too. Outcomes: `present` to `write_ledger`; `missing` and `error` to `<ask>`, resuming at `check_review_file`. Heartbeat: `[setup · preflight] → check_review_file`.
  - `write_ledger` through `mark_screened` keep their nodes, outcomes and edges.
  - `commit_marked`'s `committed` goes to `check_tree` instead of `setup_done`.
  - `check_tree` is a new function node, function `check_tree`, heartbeat `[setup · tree] → check_tree`. Outcomes: `unmodified` to `setup_done`; `modified` and `error` to `<ask>`, resuming at `check_tree`.
  - Declare the outcomes `unmodified` and `modified` in the vocabulary.
- [ ] `outerLoopScripts.ts` → `OUTER_LOOP_SCRIPTS`: add the row after `task_setup.graph.json`'s, with `subdir: 'flows'`, `mode: 0o644`, `agentInvocable: false` and a comment in the neighbours' form.
- [ ] `outer-loop-scripts.test.mjs` → `WALKER_FILES`: add `['flows/user_review_setup.graph.json', 0o644]` after the setup graph.

**Verification:**

- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes.
- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/user_review_setup.graph.json` accepts the graph.
- `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/user_review_setup.graph.json`, from the repository root, reports no violation. If that command is refused, record it as not run.

**Deviations from plan:**

- `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/user_review_setup.graph.json` was not run: the permission mode refused it (*"Permission to use Bash has been denied because Claude Code is running in don't ask mode"*). The claim that the graph breaks no GraphScene check rests on the schema validation, which passed, and on a diff against `task_setup.graph.json` showing only the changes this task names.

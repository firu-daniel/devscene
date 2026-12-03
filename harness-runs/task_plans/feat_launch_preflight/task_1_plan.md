### Task 1 — Ship the `task_setup` graph beside the planning graph

**Goal:** Add the setup graph, `cli/templates/scripts/flows/task_setup.graph.json`, to the outer-loop files `init` copies verbatim into an adopter's `<scriptsDir>/flows/`, so the run driver finds it beside `task_plan_writing.graph.json`. Bring the two cli READMEs that describe `flows/` as holding one graph in line with that.

**Where this layer stops.** This task ships the graph as data. Binding its function is not this task's work: `check_task_prompt` and the table `SETUP_FUNCTIONS` are Task 5's. Holding the graph to that table is Task 6's, loading and walking it is Task 7's, and Task 8 hashes it. Adding it to gate `3g`'s `validate:graphscene-schema` script is Task 10's. The node ids, function name, binding names and outcome names below are the contract those tasks restate, so spell them exactly.

### Targets

- `cli/templates/scripts/flows/task_setup.graph.json` (new) — the setup graph.
- `cli/src/generators/outerLoopScripts.ts` — its row in `OUTER_LOOP_SCRIPTS`.
- `cli/test/outer-loop-scripts.test.mjs` — its entry in `WALKER_FILES`.
- `cli/README.md` — the `templates/` paragraph.
- `cli/templates/scripts/README.md` — the outer-loop family paragraph.
- `cli/templates/scripts/flow-walker.sh` — one header REPRO line only.

**Work:**

- [ ] `task_setup.graph.json`: write a format-6 graph, the same top-level shape as `task_plan_writing.graph.json` (every key the schema requires). It carries:
  - `"flow": "task_setup"` and a `description`. The description says the graph is the task engine's setup row, walked by the run driver on every launch before the ledger is read, and that its one function node checks the task prompt's presence.
  - `vocabulary.outcomes` `present`, `missing` and `error` (`{ "held": true }`, as the planning graph declares it).
  - `vocabulary.bindings`: `"<ask>": { "primitive": "interrupt", "resumeOutcome": "answered" }` and `"<setup_done>": { "primitive": "end" }`.
  - `vocabulary.predicates` `{}` and `vocabulary.functions` `{ "check_task_prompt": {} }`.
  - `"start": "check_task_prompt"` and `"entries": ["check_task_prompt"]`.
  - `counters` `{}`, `paths` `{}` and `reports` `[]`.
  - Two nodes:
    - **`check_task_prompt`**, the one function node: `"kind": "function"`, `"function": "check_task_prompt"`, `"heartbeat": "[setup · preflight] → check_task_prompt"`. Its `outcomes` are `present` → `{ "to": "setup_done" }`, `missing` → `{ "binding": "<ask>", "resume": "check_task_prompt" }` and `error` → `{ "binding": "<ask>", "resume": "check_task_prompt" }`.
    - **`setup_done`**, the terminal node: `{ "kind": "terminal", "binding": "<setup_done>" }`, the same shape as the planning graph's `convergence` node.

  GraphScene refuses an `end` binding on an edge (`graphscene/src/graphscene/engine/vocabulary.py` → `_binding_edge_violations`: "binding '<name>' is an end; only a terminal node takes one"), so `present` reaches `<setup_done>` only through `setup_done`, which also gives the graph the terminal the static `reaches-terminal` check needs. No node carries a `ledger` edge: a setup row owns no ledger entry. Where the schema refuses an empty object or array (it sets `minProperties` and `minItems` in places), keep the planning graph's corresponding shape and make the smallest change that validates. Record any such change in the description.
- [ ] `outerLoopScripts.ts`: add `Object.freeze({ file: 'task_setup.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false })` beside the planning graph's row. Write a comment in that row's style: the setup graph the watcher's `--flows` directory carries for the run driver `devscene-run-driver`, which no session walks.
- [ ] `outer-loop-scripts.test.mjs`: add `['flows/task_setup.graph.json', 0o644]` to `WALKER_FILES`, so the existing case asserts it lands verbatim, with its mode, and that a re-run keeps it.
- [ ] The two READMEs:
  - **`cli/README.md`.** Replace "with the planning flow's one graph beside them under `flows/`, `task_plan_writing.graph.json`, which the walker and the run driver walk" with a sentence naming both graphs. The walker and the run driver walk `task_plan_writing.graph.json`, and only the run driver walks `task_setup.graph.json`, its setup row.
  - **`cli/templates/scripts/README.md`.** Where the paragraph names "its graph `flows/task_plan_writing.graph.json`, whose second reader is the run driver", add the setup graph `flows/task_setup.graph.json` and state that the run driver is its only reader. Leave the later sentence about the graph `flow-walker.sh` passes to `devscene-flow-walker` as it is.

  Also edit `cli/templates/scripts/flow-walker.sh`'s header REPRO. The `current … --branch feat_x` example's expected message becomes `no walk in progress at <root>/<state_dir>/.flow_walker_state/task_plan_writing/feat_x.json: ...`. This is the per-flow walk path Task 4 introduces: `<stateDir>/.flow_walker_state/<flow>/<percent-encoded branch>.json`. Change no line of the script's body.

**Verification:**

- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes, with the new `WALKER_FILES` entry asserted.
- From the repository root, after `bash scripts/python-service.sh provision`: `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/task_setup.graph.json` exits `0`. The graph passes GraphScene's schema, vocabulary and static checks (`.claude/context/graphscene.md` → `## The command line`).
- `git grep -n 'ledger' -- cli/templates/scripts/flows/task_setup.graph.json` prints no `"ledger":` edge.

**Deviations from plan:**

- **Evidence downgrade: the `graphscene check` bullet was not executed.** `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/task_setup.graph.json` was refused by the permission layer ("Permission to use Bash has been denied because Claude Code is running in don't ask mode"). The claim rests instead on reading `graphscene/src/graphscene/schemas/flow-graph.schema.json`: every required top-level key is present; `vocabulary.outcomes` and `vocabulary.bindings` carry `minProperties: 1` and are non-empty; `predicates`, `functions`, `counters`, `paths` and `reports` carry no `minProperties` / `minItems`, so the empty shapes stand unchanged and the description records no schema-driven change; `functionNode` admits `heartbeat`; both binding edges carry only `binding` and `resume`. The vocabulary and static checks (`_binding_edge_violations`, `reaches-terminal`) were not executed; the graph routes no `end` binding on an edge and reaches the terminal `setup_done`. Task 10 adds the file to gate `3g`'s `validate:graphscene-schema`, and the Run gates phase's whole-tree run verifies it from then on.
- **The `git grep` bullet** printed nothing because the new file is untracked at the time of the check; `grep -n '"ledger"'` over the working file also printed nothing.

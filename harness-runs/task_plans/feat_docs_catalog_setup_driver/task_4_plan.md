### Task 4 — Register the `docs` engine and its setup row

**Goal:** Add the `docs` engine to the flow host's engine tables, with one setup row and no phase rows, and hold its graph to the same agreement checks as the other setup graphs.

**Depends on:** Task 1, which ships `cli/templates/scripts/flows/docs_catalog_setup.graph.json`, flow `docs_catalog_setup`. Task 3, which adds `DOCS_ENGINE` (`"docs"`) to `records/ledger.py` and `CHECK_DOCS_CHECKLIST` (`"check_docs_checklist"`), a key of `SETUP_FUNCTIONS`, to `host/setup_functions.py`. In the graph that function's `missing` outcome binds the stop `<no_checklist>` with the reason `missing`.

**Where this task stops.** `ENGINES` accepts `docs` once this lands, but `run_engine` still asks for a ledger after the setup row. Task 5 changes that, and the watcher launches the engine only from Task 11 on.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_exits.py`
- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_run_driver_command.py`

**Work:**

- [ ] In `host/phases.py`, add `DOCS_CATALOG_SETUP_PHASE = Phase("docs_catalog_setup", (), "[setup-drive] ")`, the `PHASE_TABLES` row `DOCS_ENGINE: ()` after the other two, and the `SETUP_TABLES` row holding that phase. Say in the docstring that this engine has no ledger and no phase rows, because the engine session does everything after the start.
- [ ] In `host/run_exits.py`, add `DOCS_ENGINE: "/devscene:branch-start-docs-autonomous"` to `REENTRY_COMMANDS`, so a STOP names the right command.
- [ ] In `tests/core_agreement.py`, add the flow to `CORE_FOR_FLOW` (`plugin/commands/branch-start-docs-autonomous.md`), `PROMPT_SOURCE_DOCUMENTS` (`plugin/instructions/prompt_injection_screen.md`) and `_FUNCTION_TABLES` (`SETUP_FUNCTIONS`). Exempt `docs` alone from check 15's missing-template refusal, and in its place report any row its phase table holds. An empty table of another engine with no template block is still refused, as an existing case holds.
- [ ] Add a check, `missing-checklist-stops`, numbered 23 and run for this flow only: `check_checklist` is a function node running `check_docs_checklist`, and its `missing` edge binds a stop with the reason `missing`. Use `_stop_violations`. It fails when the edge is absent, routes to a node or parks.
- [ ] In `test_core_agreement.py`, load the real graph in `_real_graphs()`, assert it has no violation, and plant one case per clause: `missing` absent, `missing` bound to `<ask>`, `missing` routed to a node, the node absent, and a phase row given to the `docs` engine. Update the cases that list every graph. In `test_phases.py`, update `ENGINES`, `SETUP_FLOWS` and the docstring, and assert the new rows and the graph's path. In `test_run_driver_command.py` → `test_a_malformed_command_line_is_a_usage_fault`, change the two expected texts, for the engines `review` and `bogus`, to end `(known: task, user_review, docs)`, since the usage fault lists `ENGINES`.

**Verification:**

- `devscene-flow-host/tests/test_core_agreement.py`, `devscene-flow-host/tests/test_phases.py` and `devscene-flow-host/tests/test_run_driver_command.py` pass. The first loads the shipped graph through `load_graph_file`, which holds it to the schema and GraphScene's static checks.
- The tables of `task` and `user_review` are unchanged, so their graph digests are too and no run of theirs parks on a graph change.

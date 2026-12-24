### Task 1 — Remove the session hand-off routes from the Run gates and docs graphs

**Goal:** The four shipped graphs carry no route that ends a walk with its ledger entry open: the Run gates graphs lose the `in_session` outcome, and the docs graphs park on a docs phase found off and close their entry on a list that cannot be read.

**Where this layer stops.** This task changes graph data and script comments only. The host functions these edges name are Task 4's (`run_gate_round`) and Task 9's (`check_docs_survey`, `settle_docs_phase_off`), and Task 4 and Task 9 change the flow host's agreement checks to match. Until they land, `devscene-flow-host` suites that load these graphs fail; that is expected, and no compatibility edge is kept, because the graphs are unreleased.

### Targets

- `cli/templates/scripts/flows/task_run_gates.graph.json`
- `cli/templates/scripts/flows/user_review_run_gates.graph.json`
- `cli/templates/scripts/flows/task_docs_survey.graph.json`
- `cli/templates/scripts/flows/user_review_docs_survey.graph.json`
- `cli/templates/scripts/launch-sandboxed-gates.sh` (header comments only)
- `cli/templates/scripts/run-test-suite.sh` (header comments only)

**Work:**

- [ ] Both Run gates graphs: delete `in_session` from `vocabulary.outcomes` and from `nodes.gates.outcomes`. Keep the terminal node `gates_end`, which `push` still reaches. In `description`, replace the sentence about the engine session (*"The engine session is handed off at G only on a launcher answer of in-session."* in the task graph, *"The walk ends at gates_end only on a launcher answer of in-session, so the engine session runs the round's Run gates."* in the round graph) with: the driver runs the round unsandboxed itself when the launcher answers `in-session`, and the walk ends at `gates_end` only after the pass is pushed.
- [ ] Both docs graphs, vocabulary: delete the outcome `listed`; add the outcomes `phase_off`, `phase_on`, `skipped` and `unreadable`, each `{}`; add the function `settle_docs_phase_off`.
- [ ] Both docs graphs, nodes: in `check`, replace `listed` with `"phase_off": {"to": "switched_off"}` and `"unreadable": {"to": "tick"}`; in `survey`, route `phase_disabled` to `switched_off` (the document nodes' `phase_disabled` edges stay as they are). Add the function node `switched_off`, function `settle_docs_phase_off`, with exactly these outcomes: `phase_off` binds `<ask>` resuming at `switched_off`; `phase_on` goes to `check`; `skipped` goes to `survey_end`; `landed_wrong` and `error` each bind `<ask>` resuming at `switched_off`. In `description`, replace *"The walk ends with … open in two cases only …"* and the claim that no failure parks with the new behaviour: a docs phase found off parks at `switched_off`, and an unreadable committed list goes to `tick`. The two graphs must stay equal but for `flow` and `description`.
- [ ] `launch-sandboxed-gates.sh`, comments only: where the header says a gate run's session-written code *"never runs unsandboxed"* (WHY IT EXISTS), add that the one exception is the repository's own choice, a base profile with `.sandbox.enabled` `false`. In the exit map's row `4`, state who acts on `in-session`: an orchestrating session issues the run form, and the run driver starts it itself (`devscene-flow-host/src/devscene_flow_host/host/gate_round.py`). In ENDING A ROUND, add that a round the driver started unsandboxed has no `--supervise` process, and the driver finds its worker by the `args` `run-test-suite.sh`'s launch line gives it. Change no executable line.
- [ ] `run-test-suite.sh`, comments only: under WHAT the run form does (THE WAIT FORM, AND WHY IT EXISTS), add that the run driver issues the run form directly when the launcher answers `in-session`, in a session of its own, and that the worker's `args`, `bash <scripts dir>/run-test-suite.sh <label>`, are the driver's contract, so the detach line's `exec bash … "$label"` must keep that shape. Change no executable line.

**Verification:**

- `git diff` of the two shell files shows comment lines only.
- Each graph parses as one JSON object, and `grep -n 'in_session\|"listed"' cli/templates/scripts/flows/*.graph.json` prints nothing.
- A `diff` of the two docs graphs shows only the `flow` and `description` lines.
- Every outcome named in a node of the four graphs is declared in that graph's `vocabulary.outcomes`, and every declared function is used by a node.

### Task 1 — Extend the `task_setup` graph template with the screen's nodes and the `<screen_park>` binding

**Goal:** Make `cli/templates/scripts/flows/task_setup.graph.json` the contract every later task binds to. It must declare the screen's six function nodes, its one reviewer dispatch node and the new `<screen_park>` interrupt binding. `check_task_prompt`'s `present` must now lead into the screen instead of straight to `setup_done`.

**Where this layer stops.** This task writes the graph only. It binds no function: the six function names are bound by **Task 5** (`host/screen_functions.py` → `SCREEN_FUNCTIONS`, composed into `SETUP_FUNCTIONS`). The `promptSource` heading this file names is created by **Task 2**. The host's handling of `<screen_park>` is **Task 7**'s. The self-adopted copy `scripts/flows/task_setup.graph.json` is **Task 9**'s. Until Tasks 5–8 land, the flow host's own suites over this graph are expected to fail, so none is run here.

### Targets

- `cli/templates/scripts/flows/task_setup.graph.json`

**Work:**

- [ ] **Vocabulary.** Keep `present`, `missing`, `error` (`held: true`), `<ask>` and `<setup_done>`, and add:
  - the outcomes `clear`, `screen`, `unsafe`, `parked`, `discarded`, `SAFE`, `UNSAFE`, `blocker`, `safe`, `absent`, `recorded`, `committed`, `clean`, `changed` and `landed_wrong`, each `{}`. **None declares a `verdict`**, so GraphScene's check 3 (`fail-cycle-capped`) has no fail edge to cap on the cycle below.
  - the binding `"<screen_park>": { "primitive": "interrupt", "resumeOutcome": "answered" }`.
  - the functions `screen_plan`, `screen_park`, `screen_verdict`, `record_screened`, `commit_screened` and `commit_rescreened`, each `{}`. Recording a `SAFE` pair takes two of them, one effect each: `record_screened` writes the ledger line, and `commit_screened` commits the ledger.
- [ ] **Nodes.** These ids and edges are the exact contract Tasks 5 and 7 restate:
  - `check_task_prompt`: `present` → `{ "to": "screen_plan" }`. `missing` and `error` are unchanged.
  - `screen_plan` (function `screen_plan`):
    - `clear` → `commit_rescreened`
    - `screen` → `screen_review`
    - `unsafe` → `screen_park`
    - `error` → `<ask>`, resume `screen_plan`
  - `screen_park` (function `screen_park`):
    - `parked` → `<screen_park>`, resume `screen_park`
    - `discarded` → `screen_plan`
    - `clear` → `screen_plan`
    - `error` → `<ask>`, resume `screen_park`
  - `screen_review`:
    - `"kind": "dispatch"`, `"agent": "prompt-injection-reviewer"`, no `prompts`.
    - `"promptSource": "instructions/prompt_injection_screen.md → ## The steps → ### The reviewer's dispatch block"`. This string is byte-exact and is the heading Task 2 creates.
    - `SAFE`, `UNSAFE` and `blocker` → `screen_verdict`.
    - `error` → `<screen_park>`, resume `screen_plan`.
  - `screen_verdict` (function `screen_verdict`):
    - `safe` → `record_screened`
    - `parked` → `<screen_park>`, resume `screen_verdict`
    - `discarded` → `screen_plan`
    - `absent` → `screen_plan`
    - `error` → `<ask>`, resume `screen_verdict`
  - `record_screened` (function `record_screened`):
    - `recorded` → `commit_screened`
    - `absent` → `screen_plan`
    - `error` → `<ask>`, resume `record_screened`
  - `commit_screened` (function `commit_screened`):
    - `committed` → `screen_plan`
    - `landed_wrong` → `<ask>`, resume `commit_screened`
    - `error` → `<ask>`, resume `commit_screened`

    Its decision reads nothing held in memory, so an answered park that resumes here makes the commit again from what is on disk.
  - `commit_rescreened` (function `commit_rescreened`):
    - `committed` → `setup_done`
    - `clean` → `setup_done`
    - `changed` → `screen_plan`
    - `landed_wrong` → `<ask>`, resume `commit_rescreened`
    - `error` → `<ask>`, resume `commit_rescreened`
  - `setup_done` is unchanged.
  - **Heartbeats.** The two node kinds take different forms, because the format-6 schema constrains them differently:
    - Each new **function** node gets a heartbeat in the existing `[setup · preflight] → <node>` form, written as `[setup · screen] → <node>`. A function node's heartbeat has no pattern to match, which is why `check_task_prompt`'s is valid today.
    - The **dispatch** node `screen_review` gets `[setup · screen · iter {iteration}] → prompt-injection-reviewer`. A dispatch node's heartbeat **must** carry `{iteration}`: `graphscene/src/graphscene/schemas/flow-graph.schema.json` → `definitions.dispatchNode.heartbeat` has `"pattern": "\\{iteration\\}"`, as every dispatch heartbeat in `task_plan_writing.graph.json` does. Without it, `load_graph` rejects the whole graph at stage `schema`. The setup graph declares no `iteration` counter, so the host renders the placeholder blank (`devscene-flow-host/src/devscene_flow_host/commands/render.py` replaces `{iteration}` with `""` when the dispatch carries no `iteration` counter). That is expected, not a defect.
- [ ] **`description`.** Rewrite it to state the following:
  - the preflight node, then the prompt-injection screen as a fixed cycle — `screen_plan`, one `prompt-injection-reviewer` dispatch per `screen` file, `screen_verdict`, `record_screened`, `commit_screened`, then back to `screen_plan`;
  - the passed-edit commit before `setup_done`;
  - that `<ask>` parks are written by the host and resume at their node, while `<screen_park>` parks were written by the screen script, or, at the reviewer node, are its fail-closed halt;
  - that no node carries a ledger edge;
  - that the run driver `devscene-run-driver` is its only reader.

**Verification:**

- `jq empty cli/templates/scripts/flows/task_setup.graph.json` exits 0.
- **Schema.** `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/task_setup.graph.json` prints `cli/templates/scripts/flows/task_setup.graph.json valid` and exits 0. This is the validator form gate leg `3g` runs over this same file, so a dispatch heartbeat without `{iteration}`, or any other schema breach, shows here rather than first at Run gates. `jq empty` alone checks only that the file is JSON.
- **Dispatch heartbeat.** `jq -r '.nodes.screen_review.heartbeat' cli/templates/scripts/flows/task_setup.graph.json` prints a line containing `{iteration}`.
- **Function-node edges.** Every function node declares an `error` edge bound to `<ask>` that resumes at itself. Every function-node outcome bound to `<ask>` or `<screen_park>` resumes at that node itself. These are the shapes `devscene-flow-host/tests/core_agreement.py` checks 12 and 14 hold.
- **Ledger edges.** No node carries a `ledger` key. Check 15 forbids one on a setup graph.
- **Cycle.** Read the cycle by hand. Every node from `screen_plan` back to it is reachable, `setup_done` is reachable from `screen_plan` through `clear` → `commit_rescreened`, and no declared outcome carries `verdict`.

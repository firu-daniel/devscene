### Task 2 — Extend `task_run_gates.graph.json` with the writer, the architecture gate, the G.3 commit and its parks

**Goal:** Make the shipped Run gates graph walk G.2 and G.3. After a `fail` below the round cap, and on G.0's pending-answer arm, it dispatches `test-fix-plan-writer`. It gates a plan with fixes through `architecture-reviewer` under a cap of 5, commits and pushes the plan, and returns to `resolve`. A `fixable: 0` plan without the `Park answer:` clause is committed, pushed, then parked.

**Depends on:** Task 1, which creates the three headings this graph's `promptSource` values cut, byte for byte: `instructions/plan_orchestration_instructions_core.md → ## Phase G — Run gates → ### G.2 Write and review the test fix plan`, `… → ### G.2.1 Architecture gate over the test fix plan` and `… → ### G.2.2 Revise the test fix plan`. Each carries one fenced block.

**Where this layer stops.** This task writes the graph only, and this file is the one place its node ids, function names, outcomes and stop reasons are defined. They are the contract the host consumes. Binding `commit_test_fix_plan` and the new outcomes is **Task 6**'s, the dispatch prompts and return mapping are **Task 4**'s, writing the parks for the stop reasons is **Tasks 5 and 7**', and the core-agreement checks are **Task 9**'s. This task does not edit `scripts/flows/task_run_gates.graph.json`: the self-adopted copy is re-rendered after merge.

### Targets

- `cli/templates/scripts/flows/task_run_gates.graph.json`

**Work:**

- [ ] `vocabulary`: add the outcomes `answer`, `round_cap`, `returned`, `not_fixable`, `questions` and `unfixable` (each `{}`), `blocker` (`{"held": true}`), `PASS` (`{"verdict": "pass"}`) and `FAIL` (`{"verdict": "fail"}`). Add the function `commit_test_fix_plan`. Add `not_fixable`, `questions`, `blocker`, `error` and `cap` to `<escalate>`'s `reasons`, beside `branch_gone`. Add `"counters": {"iteration": {"cap": 5}}`. Leave `<ask>` and `<gates_end>` as they are.
- [ ] Re-route the existing nodes. `resolve`: `run` → `gates`, the new `answer` → `write`, `hand_off` → `gates_end`, and `error` unchanged. `gates`: `passed` → `flip`, `failed` → `write` (was `gates_end`), the new `round_cap` → `gates_end`, `in_session` → `gates_end`, `interrupted` → `resolve`, and `error` unchanged. `flip`, `push` and `gates_end` stay unchanged.
- [ ] Add three dispatch nodes. Each declares no `findingsFolder` (its folder carries `<gate_round>`, which a rendered `findingsFolder` cannot) and no `prompts`.
  - **`write`** — `agent` `test-fix-plan-writer`; `heartbeat` `[G · test-fix-plan · iter {iteration}] → test-fix-plan-writer`; `promptSource` the `### G.2` heading. Outcomes: `returned` → `arch`; `not_fixable` → `commit_plan`; `questions`, `blocker` and `error` → `<escalate>` with the reason of the same name.
  - **`revise`** — same `agent` and `heartbeat`; `promptSource` the `### G.2.2` heading. Outcomes as `write`'s.
  - **`arch`** — `agent` `architecture-reviewer`; `heartbeat` `[G · test-fix-plan · arch · iter {iteration}] → architecture-reviewer`; `promptSource` the `### G.2.1` heading. Outcomes: `PASS` → `commit_plan`; `FAIL` → `revise` with `"increment": "iteration"` and `onCap` → `<escalate>` reason `cap`, summary `the test fix plan did not pass its architecture gate in {cap} iterations`; `blocker` and `error` → `<escalate>` with that reason.
- [ ] Add three function nodes, each with `error` → `<ask>` resuming at itself (check 12) and, for the commit, `landed_wrong` → `<ask>` resuming at itself (check 14).
  - **`commit_plan`** — `function` `commit_test_fix_plan`, the G.3 commit. Outcomes: `committed` → `plan_push` with `"reset": "iteration"`; `unfixable` → `unfixable_push` with `"reset": "iteration"`.
  - **`plan_push`** and **`unfixable_push`** — `function` `push_branch`. On `push_held`, `error` and `branch_gone` both copy the existing `push` node. On `pushed`, `plan_push` goes → `resolve`, and `unfixable_push` → `<escalate>` with reason `not_fixable`.
- [ ] Rewrite `description` to say what the graph now does. `resolve` derives the round as G.0 does. On `fail` below the round cap, or on G.0's pending-answer arm, `write` → `arch` (FAIL → `revise`, capped at 5) → `commit_plan` → push → `resolve`. A `fixable: 0` plan without the clause commits, pushes and parks. The engine session is handed off at `G` on G.0's `fix` arm, on `in-session` and on a `fail` at the round cap. A wait interrupted by STOP, the kill switch or a PAUSE returns to `resolve`.

**Verification:**

- The file parses as JSON: `jq empty cli/templates/scripts/flows/task_run_gates.graph.json` exits 0. GraphScene's schema and static checks run when Task 9's and Task 10's test files load the graph, not here.
- Every new node id, function, outcome and reason above appears in the file exactly as spelled here, so Tasks 4–7 and 9 bind the same names.
- Every `promptSource` value equals the corresponding heading in Task 1's table, byte for byte.

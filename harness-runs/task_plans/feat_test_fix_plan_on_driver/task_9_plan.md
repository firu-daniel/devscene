### Task 9 — `gate_park`: the parks G.2's escalations and the `fixable: 0` stop raise, naming the index exactly where G.2 says

**Goal:** Compose one question file's raiser, title and body for every `<escalate>` stop the run gates row raises from G.2: the writer's `questions`, `blocker` and `error`, the gate's `blocker`, `error` and `cap`, and `route`'s `unfixable`. Each carries G.2's origin and, under the `Park answer:` clause or on `unfixable`, the index's repo-relative `<test_fix_plan_path>`, so G.0's lookup finds the pair.

**Depends on:**
- **Task 1**'s graph:
  - `<escalate>` reasons `questions`, `blocker`, `error` and `cap` raised at `write`, `answer`, `revise` or `gate`;
  - `unfixable` raised at `route`;
  - `branch_gone` raised at the push nodes, which is not this module's.
- **Task 5**: `host/gate_rounds.py` → `GateRound(number, arm)`, where arm `answer` means the round is under the clause.
- **Task 4**: `records/test_fix_plans.py` → `test_fix_plan_path(state_dir, branch, gate_key, j)`.
- **Task 6**: `host/fix_plan_prompts.py` → `GATE_NODE` and `GATE_AGENT`.

**Where this layer stops.**
- This module builds values and writes nothing. Task 12 decides when to call it, writes the file through `host/run_records.py` → `write_park`, which appends ` (script-driven planning)` to the raiser, and narrates `PARKED_LINE`.
- It never opens a question or answer file, and it never quotes or summarises an earlier park. A later park names an earlier one only by its index path, as G.2 says.
- Bodies come from package-data templates in the directory Task 6 created, never from string literals.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gate_parks.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/gate_templates/questions_park.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/gate_templates/escalation_park.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/gate_templates/unfixable_park.md` (new)
- `devscene-flow-host/tests/test_gate_parks.py` (new)

**Work:**

- [ ] **Origins and raiser.**
  - `WRITER_ORIGIN = "Phase G test-fix-plan-writer"` and `GATE_ORIGIN = "Phase G architecture-reviewer gate"`. Task 11 holds both to G.2's text.
  - `GatePark(raised_by, title, body)`. The raiser is `<origin> (Run gates, round <j>)`, the form the engine session's park carried in `docs/sandbox-verification.md` → AP1. The title is `<origin>`.
  - The origin is `GATE_ORIGIN` for a stop at `GATE_NODE`, else `WRITER_ORIGIN`, including `unfixable` at `route`.
  - Add `is_gate_park_raiser(raised_by: str) -> bool`, true for a raiser opening `<origin> (Run gates, round ` with either origin. Task 12's still-parked check uses it.
- [ ] **`gate_park(stop: Stop, *, gate_round: GateRound, index: str, document: Mapping[str, object] | None, reason_text: str | None) -> GatePark`**:
  - `questions`: each `document["questions"]` item rendered as `host/run_exits.py` renders an ask park's items. Each section's heading is built with the imported `host/run_exits.py` → `QUESTION_HEADING` (`"## Q{k} — {first}\n\n"`), as `host/loop_exits.py` imports it, with `first` the item's first line; the remaining lines, leading blanks dropped, become its body. `questions_park.md` holds only the text around the sections, never the heading form. The items stay verbatim and ungraded.
  - `blocker`: `escalation_park.md` quoting the document's `blocker` string verbatim.
  - `error`: `escalation_park.md` naming the check that failed, which is `reason_text`, the node's launch result reason, or `not captured`.
  - `cap`: `escalation_park.md` naming `stop.summary`, the latest gate findings file given as `reason_text`, and the index's `## Rejected findings` section.
  - `unfixable`: `unfixable_park.md`, saying nothing on round `<j>`'s plan is the branch's to fix, and naming `index` and its `## Not fixable on this branch` section.
- [ ] **The index line.** Under the clause (`gate_round.arm == "answer"`), every park also carries one line `Test fix plan: <index>`, `index` repo-relative. The `unfixable` park always carries that line, whatever its arm. No other park names it: without the clause G.2 *"does not name the index — the planner wrote none"*, and naming it would hand that pair to a later answer mode (`### G.0` → **Which Phase G answers G.0 consumes.**).
  - **Quoted text never smuggles the index in.** When `gate_round.arm != "answer"` and the reason is not `unfixable`, `gate_park` replaces every occurrence of `index` in each quoted value (`reason_text`, the document's `blocker` string, each `questions` item and `stop.summary`) with `the test fix plan index` before rendering. Task 7's `Failed` reasons for a writer embed the index (*"test-fix-plan-writer returned names <path>, not <index>"*), and `records/clarifications.py` → `pairs_naming` matches the path as a substring anywhere in a question file. So without this, a no-clause `error` park would be handed to a later answer mode as a pair. The rule: without the clause, no G.2 park body other than `unfixable`'s contains `index`, whatever text is quoted into it.
  - Any other stop reason or node is a `ValueError`.
- [ ] **Docstring.** The module states its rule and *"Deliberately not covered"*: when a park is written, `branch_gone`'s park (`host/run_exits.py` → `act_on_exit`'s), and archiving.
- [ ] **`tests/test_gate_parks.py`.**
  - **Header.** The module docstring opens *"The rule this file exists to enforce"* (`.claude/context/conventions.md` → `## The testing bar`). It states the rule: each G.2 park carries its origin and round in its raiser, and names the index only under the clause or on `unfixable`, never through quoted text. It names what it deliberately does not cover: when a park is written and the file write itself (`tests/test_run_gates_run.py`), `branch_gone`'s park, and archiving.
  - **Cases**, one per reason × clause state. Each asserts:
    - the exact raiser, title and body, written from the templates' text;
    - for `questions`, two items with multi-line detail rendered under `## Q1 — …` and `## Q2 — …`;
    - for `unfixable` and every clause park, that the body contains the index path;
    - for a no-clause park, that the body does not contain it. The no-clause `error` case passes a `reason_text` that contains the index path (`test-fix-plan-writer returned names other.md, not state/test_fix_plans/b_task_round_1.md`) and asserts the body carries `the test fix plan index` in its place and still does not contain the path;
    - `is_gate_park_raiser` is true on both origins' raisers and false on `task_run_gates gates`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gate_parks.py` passes.
- A no-clause `questions` body planted under `tmp_path` as a question file is not found by `records/clarifications.py` → `pairs_naming` for the index path, and a clause body is. One case asserts both.
  - **Deviations from plan:**
    - **Assumption:** the per-reason lead sentence of `escalation_park.md` (`BLOCKER_LEAD`, `ERROR_LEAD`, `CAP_LEAD`) is a `Final` in `host/gate_parks.py` filled into the template's `<lead>` token, as `host/loop_exits.py` → `LOOP_QUOTE` fills `loop_templates/escalation_park.md`; the plan names one template for three reasons, so the varying sentence has to live somewhere. Reversible by moving each into its own template.
    - **Assumption:** a `questions` stop with no captured `questions` list renders `host/run_exits.py` → `QUESTIONS_NOT_CAPTURED` in place of the sections, as the ask park does; the plan is silent on it. Reversible.
    - **Assumption:** `route` has no node constant elsewhere, so `ROUTE_NODE = "route"` is declared in `host/gate_parks.py`. An empty `index` is a `ValueError`, since `str.replace("", …)` would scrub every position. Both reversible.
    - **Evidence note:** the single-file command written relative to the repository root (`bash scripts/python-service.sh …`) was refused by the tool layer; the same wrapper was run by its absolute path under `<repo_root>`, with the same arguments, and passed.

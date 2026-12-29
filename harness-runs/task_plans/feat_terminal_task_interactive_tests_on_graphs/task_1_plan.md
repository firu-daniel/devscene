### Task 1 — Give the tester's prompt a heading of its own

**Goal:** `### E.1 Run QA (one qa-tester dispatch per test case)` of the orchestration core holds one fenced block, the tester's prompt, so that a graph node can name it as its `promptSource`.

**Why.** The flow host cuts an agent's prompt out of the core by heading (`devscene-flow-host/src/devscene_flow_host/records/prompt_blocks.py` → `read_prompt_blocks`). A heading ends at the next `## ` or `### ` line, a `#### ` line does not end it, and the node that names it needs exactly one fenced block under it. Today E.1 holds two: the dispatch block and the commit call of a passing test.

**Where this task stops.** No rule changes. The semi-autonomous flow and the user-review flow go on running Phase E from this text. Task 2 names the heading in the graph, and Task 8 fills the block.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/qa_test_instructions.md`

**Work:**

- [ ] Move the paragraph that opens **On a per-test `outcome` of `PASS`, mark that test passing immediately.**, its fenced call and the paragraph after it on idempotency under a new heading `### E.1.1 Mark a passing test`, placed between the rest of E.1 and `### E.2`. Carry the text over byte for byte.
- [ ] Leave one sentence in E.1 where the paragraph stood: on a per-test `outcome` of `PASS`, run E.1.1 right after that dispatch returns.
- [ ] Find every citer of E.1 that means the marking step with `grep -rn "E\.1" plugin docs`, and point each at E.1.1. In `qa_test_instructions.md` that is the rule against making *"E.1's `--unit ui_test_pass` call"*, which must go on forbidding that call by the step that now holds it. A citer that names E.1 for the loop stays as it is.

**Deviations from plan:**

- **Assumption:** the `docs/` hits of the grep that mean the marking step (`docs/run-phases-graph-research/` → *"E.1 mark-pass"*, `docs/work-report-research/` → the `ui_test_pass` rows) stay as written. They are dated research records of the text as it was read, and they sit outside this task's `### Targets` and the `plugin` layer. Reversible: a later `general`-layer edit can repoint them.

**Verification:**

- `### E.1 Run QA (one qa-tester dispatch per test case)` is spelled as before and holds exactly one fenced block, the one opening `ui_test_index: <ui_test_index>`.
- The diff of the core shows moved lines, one new heading, one new sentence and changed step numbers in citations, and no changed rule. The supervised flow still makes no marking call.

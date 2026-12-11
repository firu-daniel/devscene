### Task 13 — Read the test fix plan's revision prompt from `### G.2.2` in `run-gates-park-answer.test.mjs`

**Goal:** Keep `cli/test/run-gates-park-answer.test.mjs` passing on the branch tip after Task 1 splits the core's `### G.2`. Case `(a)` reads the initial-write prompt from `### G.2` and the revision prompt from `### G.2.2`.

**Depends on:** Task 1. That task splits `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates` → `### G.2 Write and review the test fix plan` into three headings, each carrying one fenced block:
- `### G.2 Write and review the test fix plan` keeps `Write the test fix plan. Branch: <branch>. Test log: <log>. Earlier logs: <paths or none>. Output: <test_fix_plan_path>. Park answer: <question_file> + <answer_file>.`, the origin line `Phase G test-fix-plan-writer`, and the by-path sentence `A later park's question file names an earlier park by its question and answer paths alone, never by quoting or summarising either file.`
- `### G.2.1 Architecture gate over the test fix plan` carries the gate's dispatch block.
- `### G.2.2 Revise the test fix plan` carries `Revise the test fix plan at <test_fix_plan_path> per architecture findings: <findings_file>. Park answer: <question_file> + <answer_file>.`, unchanged and now inside a fence.

The suite's `section()` slices a heading up to the next heading of the same or a higher level. So `### G.2`'s slice now ends at `### G.2.1`, and it no longer holds the revision prompt.

**Story-wide constraint this task acts on:** this branch moves Phase G's G.2 and G.3 onto the run driver. The core's G.2 text is still the contract both the engine session and the driver's `promptSource` read, and this suite guards it. No file outside `cli/` is edited here.

### Targets

- `cli/test/run-gates-park-answer.test.mjs`

**Work:**

- [ ] Case `(a)`: keep the initial-write assertion on `section(CORE, '### G.2 Write and review the test fix plan')`. Move the revision-prompt assertion onto a second slice, `section(CORE, '### G.2.2 Revise the test fix plan')`, and keep its expected text `` `Revise the test fix plan at <test_fix_plan_path> per architecture findings: <findings_file>. ${CLAUSE}` `` and its failure message naming that slice's `where`. Retitle the case so it names both headings, for example `(a) the Park answer clause closes both prompt forms in the core G.2 and G.2.2 and the agent contract`. The agent-contract half stays unchanged.
- [ ] Leave cases `(c)` and `(f)` on `### G.2`: the origin line and the by-path sentence stay there. Loosen no assertion and delete none.
- [ ] Header comment: correct the sentence *"no flow-graph fixture covers Phase G (the planning graph's checks cover the task-plan-writing graph only)"*. Phase G now has a flow-graph fixture: `cli/templates/scripts/flows/task_run_gates.graph.json`, held to the core by `devscene-flow-host/tests/core_agreement.py`. That fixture reaches the G.2 prompts only as fenced blocks under their headings, and it does not reach the clause's route, the consumed marker or the fork-stated lookup. Those stay this source guard's job. Also state that the revision prompt is read from `### G.2.2`.

**Verification:**

- `npm test --workspace cli -- test/run-gates-park-answer.test.mjs` passes on a tree carrying Task 1's split. This task edits that file, so it may run it.
- On that tree, `section(CORE, '### G.2 Write and review the test fix plan')` no longer contains `Revise the test fix plan at`, and case `(a)` reads that prompt from `### G.2.2`.

### Task 2 — Add the graph the run driver walks to plan a round's fixes

**Goal:** Ship `user_review_fix_planning.graph.json`, the graph of a round's fix planning, to every adopter beside the other driver graphs.

**Depends on:**

- Task 1, which puts the prompts under `instructions/user_review_fix_plan_writing_instructions_core.md → ## Dispatch blocks`: three blocks under `### The writer's dispatch blocks` (initial, revision per findings, revision per feedback), one under `### The business-parity gate's dispatch block`, one under `### The architecture gate's dispatch block`.
- Task 19, which widens GraphScene's check 9: a review loop's writer may reach its round through a chain of function nodes, when nothing but the writer and the chain itself leads to a node of that chain. `commit_lessons`, `commit_draft` and `push_draft` below are that chain, so no other node may route to one of them. Their `<ask>` resumes at the node itself are allowed.

**Where this task stops.** It adds the file and ships it. Nothing walks it yet: the functions are Task 4's, the entry decision Task 5's, the row Task 10's. The copy under `scripts/flows/` and the `package.json` validation list are Task 17's.

### Targets

- `cli/templates/scripts/flows/user_review_fix_planning.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] Write the graph in format 6, following `task_plan_writing.graph.json`. `flow` is `user_review_fix_planning`; `start` is `fix_plan_writer`; `entries` are `fix_plan_writer`, `fix_plan_round` and `commit_fix_plan`, the last for a launch that finds the passing round committed and the walk lost (Task 5); `counters.iteration.cap` is `5`; `reports` are `business_parity_review` and `architecture_review`. The one predicate is `phase_parity_off`. Functions: `commit_lessons`, `commit_fix_plan_draft`, `commit_fix_plan_round`, `commit_fix_plan`, `push_branch`. Bindings: `<ask>` and `<questions_ask>`, interrupts resuming with `answered`; `<escalate>`, a stop with the reasons `cap`, `error`, `blocker`, `branch_gone`; `<fix_plan_done>`, an end.
- [ ] Give it these paths. `{review_round}` is the user-review round's number and `{round_suffix}` is empty for round 1 and `_<n>` for round `n`; the flow host fills both before it walks (Task 5). `{round}` is the review round within the loop, as in the planning graph.
  - `user_review`: `{state_dir}/user_reviews/{branch}_review{round_suffix}.md`
  - `fix_plan_index`: `{state_dir}/user_reviews/{branch}_fix_plan{round_suffix}.md`
  - `fix_plan_files`: `{state_dir}/user_reviews/{branch}_fix_plan{round_suffix}/`
  - `revision_note`: `{state_dir}/plan_revisions/{branch}/fix_plan_{review_round}_revision_{round}.md`
  - `answers_record`: `{state_dir}/plan_revisions/{branch}/fix_plan_{review_round}_answers.md`
- [ ] Write the nodes as the table below. Every function node also routes `error` to `<ask>` resuming at itself; every commit node routes `landed_wrong`, and every push node `push_held`, the same way; every push node routes `branch_gone` to `<escalate>`. Every dispatch node routes `error` and `blocker` to `<escalate>`. No node is `atomicWithPredecessor`: the flow host's stopping rule keeps a pause away from every call (Task 8).

| Node | What it is | Where it goes |
|---|---|---|
| `fix_plan_writer` | dispatch `user-review-fix-plan-writer`, prompts `initial`, `revision`, `feedback`, source `### The writer's dispatch blocks` | `returned` → `commit_lessons`; `questions` → `commit_question_lessons` |
| `commit_lessons` | `commit_lessons` | `committed` → `commit_draft` |
| `commit_draft` | `commit_fix_plan_draft` | `committed` → `push_draft` |
| `push_draft` | `push_branch` | `pushed` → `fix_plan_round` |
| `commit_question_lessons` | `commit_lessons` | `committed` → `push_question_lessons` |
| `push_question_lessons` | `push_branch` | `pushed` binds `<questions_ask>`, resuming at `fix_plan_writer` |
| `business_parity_review` | dispatch `business-parity-reviewer`, findings folder `{state_dir}/business_parity_user_review_reviews/{branch}/user_review_{review_round}/`, skipped to the round on `phase_parity_off` | `PASS` and `FAIL` → `fix_plan_round` |
| `architecture_review` | dispatch `architecture-reviewer`, findings folder `{state_dir}/architecture_user_review_reviews/{branch}/user_review_{review_round}/` | `PASS` and `FAIL` → `fix_plan_round` |
| `fix_plan_round` | round over both gates in that order, parallel, writer `fix_plan_writer`, counter `iteration`, `convergingFrom` 2, plan `fix_plan_index` and `fix_plan_files`, revision note `revision_note` | `PASS` → `commit_round_pass`, resetting `iteration`; `FAIL` → `commit_round_fail`, incrementing it, its cap binding `<escalate>` with reason `cap`, both gates in `roundCounts`, evidence `fix_plan_index` |
| `commit_round_pass` | `commit_fix_plan_round`, args `flip: R1` | `committed` → `push_round_pass` |
| `push_round_pass` | `push_branch` | `pushed` → `commit_fix_plan` |
| `commit_round_fail` | `commit_fix_plan_round` | `committed` → `push_round_fail` |
| `push_round_fail` | `push_branch` | `pushed` → `fix_plan_writer` with prompt `revision` |
| `commit_fix_plan` | `commit_fix_plan`, args `flip: R2` | `committed` → `push_fix_plan` |
| `push_fix_plan` | `push_branch` | `pushed` → `fix_plan_done` |
| `fix_plan_done` | terminal `<fix_plan_done>` | — |

- [ ] In `outerLoopScripts.ts`, add the file's row after `user_review_setup.graph.json`, with that row's `subdir`, `mode` and `agentInvocable: false`, and a comment of the same form. Add `['flows/user_review_fix_planning.graph.json', 0o644]` to the shipped list in `outer-loop-scripts.test.mjs`, in the same place.
- [ ] State in the graph's `description` what it routes, that its dispatch blocks stay in the core, and that its only reader is the run driver.

**Verification:**

- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/user_review_fix_planning.graph.json` exits 0.
- `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/user_review_fix_planning.graph.json` prints `{"stage": null, "violations": []}`. The JSON Schema alone does not see the static checks, and every later task loads the graph through them.
- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes.
- Every function node's `<ask>` resumes at that node, and `push_question_lessons` is the only node bound to `<questions_ask>`.

**Deviations from plan:**

- **Evidence downgrade:** `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/user_review_fix_planning.graph.json` was not run: the permission mode refused the command ("Permission to use Bash has been denied because Claude Code is running in don't ask mode"). That the graph has no violations past the JSON Schema rests on reading it against `graphscene/src/graphscene/engine/vocabulary.py`, `references.py` and `static_check.py`, not on execution. The schema validation did run and passed.

### Task 13 — Core agreement holds the review graphs and their generators

**Goal:** `devscene-flow-host/tests/core_agreement.py` holds the two review graphs to the documents they duplicate, as it holds `task_implementation` — and holds what is new: the `generate` node's prompt is cut from the orchestration core, and each row's generator path tokens agree with the core's `## Setup` table. Then check 15 can accept their phase-table rows when Task 15 adds them.

**Depends on:**
- Task 1: the shipped files `cli/templates/scripts/flows/task_parity_review.graph.json` and `task_architecture_review.graph.json` — dispatch nodes `generate` (agent the reviewer, a `promptSource` into `instructions/plan_orchestration_instructions_core.md`) and `implement` (`layer-implementer`, no `promptSource`); function nodes `commit_review` (`commit_review`) and `pass_flip` (`flip_review_entry`), each routing `landed_wrong` and `error` to `<ask>` at itself, `review_push` (`push_branch`), and the `task_implementation` block's nodes.
- Task 3: each `promptSource` heading carries exactly one fenced block.
- Task 7: `entry_loop.FUNCTIONS` holds `commit_review` and `flip_review_entry`; `entry_loop.GENERATE_NODE`, `COMMIT_REVIEW`, `FLIP_REVIEW_ENTRY`.
- Task 12: `loop_rows.LOOP_ROWS`, `PARITY_REVIEW_FLOW`, `ARCHITECTURE_REVIEW_FLOW`, each review row's `generator.tokens` and `index`.

**Story-wide constraint this task acts on.** `harness-runs/lessons.md` → *"A static check guarding a 'must route to X' rule fails when the guarded outcome routes anywhere else or is missing"*, and *"When a change makes … state one rule in two places … ships the static check"*: the generator tokens restate the core's `## Setup` paths, so a check holds them.

**Where this task stops.** `host/phases.py` is Task 15's; the generator and the shipped-file equality are Task 11's.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] Rows for the two flows: `CORE_FOR_FLOW` → `plugin/instructions/unit_loop_core.md`; `LOOP_FLOWS` gains both; `_FUNCTION_TABLES` → `entry_loop.FUNCTIONS`; `PROMPT_SOURCE_DOCUMENTS` → `("plugin/instructions/plan_orchestration_instructions_core.md",)`; `_OWED_PARK` gains `COMMIT_REVIEW` and `FLIP_REVIEW_ENTRY` → `LANDED_WRONG_OUTCOME` (check 14). Flow names imported from `host/loop_rows.py`, function names from `host/entry_loop.py`.
- [ ] For a flow in `LOOP_FLOWS` whose `LOOP_ROWS` row has a generator: check 16 `loop-dispatch` holds the `GENERATE_NODE` node to the generator's `agent` (at `nodes.generate.agent`) and requires its `promptSource` (at `nodes.generate.promptSource`), every other dispatch node keeping today's clause; check 10 `prompt-source-in-core` runs on that node alone. A generator row whose graph has no `generate` dispatch node is a check-16 finding at `nodes`.
- [ ] New check 17 `generate-tokens`, run after check 16 for a generator row: every `<name>` of `generator.tokens`, and `<default_branch>`, occurs in the cut block (at `nodes.generate.promptSource`); each token template, with `{state_dir}` written `<state_dir>` and `{branch}` written `<branch>`, equals the backticked `Path` cell of the `<name>` row of the core's `## Setup (once per session)` step 2 table (at `rows.<flow>.tokens.<name>`); and the row's `index` is one of the token templates (at `rows.<flow>.index`). Reuse the module's existing `## Setup` table reader if it has one. A source that yields nothing is a finding, never an empty pass. Update the module docstring's check list.
- [ ] `test_core_agreement.py`: load both graphs read-only beside the existing three; assert `core_agreement_violations(graph, _REPO_ROOT) == []` for each; add both to the `graphs` mapping every `phase_table_violations` call passes. Negative cases on a copy of the architecture graph's JSON, one per new clause, each asserting the exact `Violation`: `generate` with agent `task-plan-writer`; `generate` with no `promptSource`; `commit_review` with its `landed_wrong` outcome removed; and check 17 with a `LoopRow` whose `arch_review_path` template differs from `## Setup` — passed in through whatever seam the check takes (a row argument, or a mapping defaulting to `LOOP_ROWS`).
- [ ] Update the test header to name the two graphs and checks 16 and 17.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes, the planning, setup and implementation graphs' cases unchanged.

**Deviations from plan:**
- `test_the_setup_flow_lists_the_screen_document` asserts the whole `PROMPT_SOURCE_DOCUMENTS` mapping, so it now also lists the two review flows' `plan_orchestration_instructions_core.md` entries. The Work item's own `PROMPT_SOURCE_DOCUMENTS` row requires this. It is the one setup-graph case that changed, and its setup-side assertion is unchanged.
- Check 17 reads `## Setup` from a new constant `GENERATOR_CORE`, not from `CORE_FOR_FLOW` (which is `unit_loop_core.md` for the review flows). Its table starts at `2. **Establish file paths.**` (`_GENERATOR_PATHS_STEP`), because `_PATHS_STEP` is `task_plan_writing_instructions_core.md`'s `2. **Paths.**`. The existing reader was factored into `_setup_table(core_lines, step)` and check 6 uses it unchanged.
- **Assumption:** check 17's block clause is skipped when `generate` declares no `promptSource` or the source cannot be read. Checks 16 and 10 already report those cases, so `test_a_generate_node_with_no_prompt_source_is_found` asserts one violation. This is reversible: removing the skip adds a second finding.
- Three cases beyond the plan's four: the cut-block clause (`<code_review_path>` absent from A2.1's block), the index clause, and the `## Setup` table that yields no row and refuses to pass. This follows the layer's "one case per clause" rule.

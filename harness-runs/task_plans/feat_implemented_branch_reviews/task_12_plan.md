### Task 12 — Declare the parity and architecture `LoopRow`s

**Goal:** Declare the two review rows once, in `host/loop_rows.py`, from the cells of `plugin/instructions/unit_loop_core.md` → `## Substitution table`'s rows `A1.5.3` and `A2.3` and the core's `## Setup` paths, and map each review flow to its row in `LOOP_ROWS`, so `run_engine`'s `_ROW_RUNNERS` and resolved check reach them.

**Depends on:**
- Task 4: `records/ledger.py` → `PARITY_REVIEW_ENTRIES == ("A1.5g", "A1.5f")`, `ARCHITECTURE_REVIEW_ENTRIES == ("A2g", "A2f")`.
- Task 7: `entry_loop.ReviewGenerator(agent: str, step: str, label: str, review_entry: str, tokens: tuple[tuple[str, str], ...])` and `LoopRow`'s last field `generator: ReviewGenerator | None = None`.

**Story-wide constraint this task acts on.** `<per_unit_review>` is off for these rows (Override F): `findings_folder` is `None`. `already_passing` escalates on these rows (the graph's, Task 1). The row id is the heartbeat's phase field — `[A2 · Item 2 · domain · iter 0]` — so `row` is `A1.5` / `A2`, and the unit label is `Item <N>`, `N` the walk position.

**Where this task stops.** It does **not** touch `host/phases.py`: Task 15 adds the rows to `PHASE_TABLES` from the flow names this task exports. Core agreement over these values is Task 13's. Being in `LOOP_ROWS` before the table names them is harmless — `run_engine` skips a row whose graph it was not given (`_held`) and runs only table rows.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_rows.py`

**Work:**

- [ ] Add `PARITY_REVIEW_FLOW: Final = "task_parity_review"` and `ARCHITECTURE_REVIEW_FLOW: Final = "task_architecture_review"`.
- [ ] `PARITY_ROW: Final = LoopRow(row="A1.5", index="{state_dir}/business_parity_branch_reviews/{branch}_parity_review.md", detail_file="{state_dir}/business_parity_branch_reviews/{branch}_parity_review/finding_{k}.md", word="Finding", heading_in_index=True, commit_unit="review_item", findings_folder=None, review_first_line="Review the in-progress review item.", unit_label="Item {n}", ledger_entry=PARITY_REVIEW_ENTRIES[1], generator=ReviewGenerator(agent="business-parity-reviewer", step="parity-review", label="the parity review", review_entry=PARITY_REVIEW_ENTRIES[0], tokens=(("story_path", "{state_dir}/story_plans/{branch}_story_plan.md"), ("parity_review_path", <the index template>), ("parity_review_findings_dir", "{state_dir}/business_parity_branch_reviews/{branch}_parity_review/"))))`.
- [ ] `ARCHITECTURE_ROW` the same with `row="A2"`, `architecture_branch_reviews/{branch}_arch_review` in every path, `ledger_entry=ARCHITECTURE_REVIEW_ENTRIES[1]`, and `ReviewGenerator(agent="architecture-reviewer", step="arch-review", label="the architecture review", review_entry=ARCHITECTURE_REVIEW_ENTRIES[0], tokens=(("story_path", …), ("arch_review_path", <the index template>), ("arch_review_findings_dir", "{state_dir}/architecture_branch_reviews/{branch}_arch_review/")))`. `implementer_extras` stays `""` for both (the row's `Implementer prompt extras` cell is `none`).
- [ ] `LOOP_ROWS` maps `IMPLEMENTATION_FLOW`, `PARITY_REVIEW_FLOW` and `ARCHITECTURE_REVIEW_FLOW`, in that order. The docstring's rule names the three rows and the `## Setup` paths the generator tokens carry; its *"Per-unit review"* item covers every row.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host typecheck` reports no error in `host/loop_rows.py`.
- `bash scripts/python-service.sh --package devscene-flow-host lint` reports nothing for `host/loop_rows.py`.

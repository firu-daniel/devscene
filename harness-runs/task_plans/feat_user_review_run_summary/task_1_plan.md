### Task 1 — Share the round's ledger ids, fix-plan paths, header parser and QA unit label from `records`

**Goal:** Make four things a user-review round's summary readers need reachable from `devscene_flow_host.records`, because `devscene-run-report` may import nothing else of this package.

**Where this task stops.** No behaviour of the driver changes. The digest keys, the statistics failure titles and the docs target list are Task 2's. The readers that use these names are Tasks 5, 6 and 7, in `devscene-run-report`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py`
- `devscene-flow-host/src/devscene_flow_host/records/unit_commits.py`
- `devscene-flow-host/src/devscene_flow_host/host/fix_item_row.py`
- `devscene-flow-host/tests/test_ledger.py`, `tests/test_branch_artifacts.py` and `tests/test_unit_commits.py`

**Work:**

- [ ] `ledger.py`, ids: add `REVIEW_QA_ENTRY = "R4"`, `REVIEW_DOCS_ENTRY = "R5d"` and `ROUND_COMPLETE_ENTRY = "R5"` as `Final`s beside the other user-review ids, each with the one-line comment its neighbours carry.
- [ ] `ledger.py`, header: extract `parse_ledger_header(text: str) -> LedgerHeader | None` from `read_ledger_header`. It takes a whole ledger's text and reads its first line. `read_ledger_header` calls it, and its answers do not change.
- [ ] `branch_artifacts.py`: add `REVIEW_FIX_PLAN = "{state_dir}/user_reviews/{branch}_fix_plan{suffix}"` (no extension: the index adds `.md`, a finding's file adds `/finding_<K>.md`; `{suffix}` is `records/review_rounds.py` → `round_suffix`'s value) and `FIX_ITEM_REVIEWS = "{state_dir}/user_review_fix_plan_point_reviews/{branch}_fix_plan/"` (one folder for every round). `fix_item_row.py` builds its index, detail file and findings folder from them, and every `LoopRow` value stays the same text, `{state_dir}`, `{branch}` and `{k}` placeholders included. Say in the module docstring which document names these paths: `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup`.
- [ ] `unit_commits.py`: add `QA_FINDING_LABEL = "QA finding"` with the record token word `Finding`, and add it to the labels `round_unit_commits` keeps. An engine session can commit a QA fix in a round. `read_unit_commits` still skips it. Correct the docstring's *"Deliberately not covered"* entry.
- [ ] Tests: the three ids; `parse_ledger_header` for a task header, a round header, a round that is not all digits and an empty text; the two paths' literal values and that `fix_item_row(1)` and `fix_item_row(2)` keep their literal index, detail and findings paths; a `QA finding` commit with a `record disposition of Finding 1 — <cause>` body, kept by `round_unit_commits` and not by `read_unit_commits`.

**Verification:**

- `host/round_closing_observations.py` is unchanged and still counts only units its own indices list: read `_own_commits` and `_fixes_changed_nothing`, which filter by label, and confirm a `QA finding` commit cannot enter either.
- `grep -rn "user_review_fix_plan_point_reviews\|_fix_plan\"" devscene-flow-host/src` finds these paths composed in `records/branch_artifacts.py` alone.
- The three edited test files pass.

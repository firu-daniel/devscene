### 4. The flow host README's name table misses three names this branch adds

**File:** `devscene-flow-host/README.md` → `## The layers`, the `host` and `records` rows of the table

The two rows list the package's functions by module. This branch added `push_waiting_commits`, `has_unpushed_commits` and the three `records/blocked_tests.py` names there, but not these:

- `unit_detail_file` (`host/loop_prompts.py`), missing from that module's group;
- `merged_indices` (`records/ui_test_rounds.py`), beside the listed `merged_index_path`;
- `read_workflow_change` (`records/workflow_change.py`), whose module the README does not name at all.

A maintainer who checks the table for an existing reader of a branch's merged indices, or of a park point's workflow change, finds none and writes a second one. The first of these happened on this branch: architecture finding 2 removed such a copy.

**Fix:** add the names only, with no other prose.

1. In the `host` row, replace `` `LoopPromptBuilder`, `FindingsMemory`, `ReviewMemory` and `EntryLoopExecutor` (`host/loop_prompts.py`) `` with `` `LoopPromptBuilder`, `FindingsMemory`, `ReviewMemory`, `EntryLoopExecutor` and `unit_detail_file` (`host/loop_prompts.py`) ``.
2. In the `records` row, replace `` `merged_index_path` and `test_index_path` (`records/ui_test_rounds.py`) `` with `` `merged_index_path`, `merged_indices` and `test_index_path` (`records/ui_test_rounds.py`) ``.
3. In the `records` row, directly after `` `blocked_problem`, `blocked_list` and `listed_causes` (`records/blocked_tests.py`), `` add `` `read_workflow_change` (`records/workflow_change.py`), ``.

**Verification:** `grep -c "unit_detail_file" devscene-flow-host/README.md`, and the same for `merged_indices` and `read_workflow_change`, each print at least `1`.

### 1. Declare the ledger entry ids `E` and `Dd` in `records/ledger.py`

**Site:** `devscene-flow-host/src/devscene_flow_host/records/task_run_phases.py` → `QA_ENTRY: Final = "E"` and `DOCS_ENTRY: Final = "Dd"`.

**Grade:** Should Fix. A shared-constant owner is bypassed, but no run gives a wrong result today, so the failure sentence cannot be completed.

**Problem.** `.claude/context/devscene-flow-host.md` → `## Shared code and constants` says: *"A record's fixed file name, directory name and fixed in-record literals are module-level `Final` constants in the module that reads or writes them, and another module imports them from there."* The flow-progress ledger's reader is `records/ledger.py`. It already owns every other ledger entry id this branch reads: `IMPLEMENTATION_ENTRY`, `PARITY_REVIEW_ENTRIES`, `ARCHITECTURE_REVIEW_ENTRIES`, `BRANCH_REVIEW_ENTRIES`, `CODE_REVIEW_ENTRY`, `SKEPTIC_REVIEW_ENTRIES`, `RUN_GATES_ENTRY`, `STATISTICS_ENTRY`, `OBSERVATIONS_ENTRY` and `CLARIFICATION_DIGEST_ENTRY`. `records/task_run_phases.py` imports all of those from `records/ledger.py`. It then declares the QA and docs ids itself, under the comment *"The task-engine ledger's QA and docs entries"*. That makes `task_run_phases.py` a second owner of the ledger's id vocabulary. A rename of `E` or `Dd` in `host/ledger_templates/task.md` would then have to find this module as well as `records/ledger.py`.

**Fix.**
1. In `devscene-flow-host/src/devscene_flow_host/records/ledger.py`, beside the other entry-id constants, add:
   - `QA_ENTRY: Final = "E"`
   - `DOCS_ENTRY: Final = "Dd"`
2. In `records/task_run_phases.py`:
   - delete the two local declarations and the comment above them;
   - add `QA_ENTRY` and `DOCS_ENTRY` to its existing `from devscene_flow_host.records.ledger import (…)` list.
3. Change no other behaviour. Keep the names `QA_ENTRY` and `DOCS_ENTRY`, so every existing use still resolves. That includes any `tests/test_task_run_phases.py` import of them. If such an import names `records.task_run_phases`, repoint it to `records.ledger`.

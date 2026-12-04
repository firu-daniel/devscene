1. `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py` → `_TASK_TEMPLATE`: the §1.3 task-ledger template is a whole markdown document held as Python string literals joined in code. It is data, not code: move it into its own template file shipped with the package, and have `render_ledger` read it, so the template reads and diffs as the markdown it renders.

Leads, for the fix plan to confirm or refute:
- A markdown file (one per engine, e.g. a `ledger_templates/task.md` beside the module) fits a line-based markdown template better than JSON, which would store the same lines as strings again. The seeding maps (`SEEDED_BY_PHASE`, `SEEDED_BY_REMOTE`, `REMOTE_SKIPPABLE`) and the placeholder constants can stay in code.
- The package ships only `.py` files and `py.typed` today. Check that the build backend puts the new file in the wheel, and that the `dist/python/` bundle and `init`'s copy under `<scriptsDir>/python/` carry it, so an adopter's driver finds it.
- The test that holds the template byte-equal to the fenced block in `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` then compares that file.

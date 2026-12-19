# Architecture review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_9_plan.md` — the surrogate replacement becomes a third inline copy.** The new cleaning bullet has `host/docs_documents_dispatch.py` spell `.encode("utf-8", errors="replace").decode("utf-8")` itself. `host/docs_survey_dispatch.py` → `_report_notes` and `host/observations.py` each already hold that expression for the same reason. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` puts a record writer's standard-library helpers in `devscene_flow_host.records`, and `.claude/context/conventions.md` → `### Where a new responsibility goes` says to import an owner instead of adding a copy. No owner exists yet, so no boundary is crossed. Add one function beside `one_line` in `records/text.py`, have the new helper call it, and list that file and its test under the task's `### Targets`.

# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_8_plan.md` / `task_11_plan.md` — the `needs_review.md` path has no named owner.** Task 8's `host/docs_files.py` writes `<state_dir>/docs_catalog/needs_review.md`, and Task 11's `host/docs_document_commits.py` commits the same path and compares it with `HEAD`. Neither task names a constant or path function for it, and `records/branch_artifacts.py` holds none today. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` requires a record's fixed file name to be a `Final` in the module that reads or writes it, imported from there by others. State the owner in Task 8 and have Task 11 import it.
2. **`task_10_plan.md` — the target path check already has a home.** Case 3 refuses a path that "is absolute, holds `..` or is not under `docs.root`". `host/docs_survey_dispatch.py` → `_check_path` makes these three checks already. `.claude/context/conventions.md` → `### Where a new responsibility goes` says to import the owner instead of adding a copy. Have Task 10 reuse it, made public where it is or moved to a shared module, with that file added to the task's `### Targets`.

## Nice to Have
1. **`task_11_plan.md` — name the artifact kinds as constants.** `.claude/context/devscene-flow-host.md` → `## Shared code and constants` has a host module name the artifact kind it commits as a `Final`. The task could say so for `docs-document`. For `docs-targets`, importing `DOCS_TARGETS_ARTIFACT` from `host/docs_survey_step.py` would make an import cycle, because Task 12 has that module use `DocsDocumentCommits`; the constant would have to move or be declared in the new module.
2. **Index order — the graph lands before the headings it names.** Task 2's `promptSource` values name four headings that Task 3 creates, while `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` puts the contract before its consumer.

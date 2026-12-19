### 2. `needs_review.md` and the docs reviews folder have no owner in `records/branch_artifacts.py`

**Site:**
- `devscene-flow-host/src/devscene_flow_host/host/docs_files.py` → `NEEDS_REVIEW`, `REVIEW_FOLDER`
- `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py` → `self._register = NEEDS_REVIEW.format(state_dir=state_dir)`
- `devscene-flow-host/src/devscene_flow_host/records/survey_range.py` → `f":(top,exclude){config.state_dir}/docs_catalog/reviews/*"`

**Problem.** `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` requires, for "A run-artifact name more than one module uses", "Its `Final` in `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py`, imported from there"; `## Shared code and constants` states the same owner.

- `NEEDS_REVIEW` is used by `host/docs_files.py` and `host/docs_document_commits.py`, and is defined in the first.
- The reviews folder is spelled twice: `REVIEW_FOLDER` in `host/docs_files.py`, and as a literal in `records/survey_range.py`, which excludes that folder from the surveyed range. `records` may not import `host`, so the two can share a name only from `records`. If one spelling changes alone, the survey range starts to include the review files. Nothing is wrong today, hence Should Fix.

**Fix.**

1. In `records/branch_artifacts.py`, beside `DOCS_TARGETS`, add:
   - `DOCS_NEEDS_REVIEW: Final = "{state_dir}/docs_catalog/needs_review.md"`
   - `DOCS_REVIEWS: Final = "{state_dir}/docs_catalog/reviews"`

   In the docstring, name both beside `DOCS_TARGETS` as paths `plugin/instructions/docs_phase_instructions.md` names, and say that these two are shared by every branch, so they carry no `{branch}`.
2. In `host/docs_files.py`, delete `NEEDS_REVIEW` and `REVIEW_FOLDER`; import the two names and build the slug's folder in `review_folder` as `DOCS_REVIEWS` filled with the state directory, then `/<slug>`, the slug cleaned as now.
3. In `host/docs_document_commits.py`, import `DOCS_NEEDS_REVIEW` from `records/branch_artifacts.py`.
4. In `records/survey_range.py`, build the exclude pathspec from `DOCS_REVIEWS`. The resulting string stays byte-identical, because `devscene-flow-host/tests/test_docs_survey_agreement.py` holds it equal to the instruction document.
5. In `devscene-flow-host/README.md`, the list of files a drive writes cites `host/docs_files.py` → `REVIEW_FOLDER` and `NEEDS_REVIEW`; point both at `records/branch_artifacts.py` under the new names.

**Verification:** the type check is clean, and no `docs_catalog/needs_review.md` or `docs_catalog/reviews` string literal in code remains under `devscene-flow-host/src/` outside `records/branch_artifacts.py`.

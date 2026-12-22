### 1. `REVIEW_FIX_PLAN` retypes the reviews directory name that `review_rounds.py` owns

**Site:** `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py` → `REVIEW_FIX_PLAN`, `"{state_dir}/user_reviews/{branch}_fix_plan{suffix}"`

**Grade:** Should Fix

**Problem.** The directory name `user_reviews` is owned by `devscene-flow-host/src/devscene_flow_host/records/review_rounds.py` → `REVIEWS_DIRECTORY`. Before this branch, `host/fix_item_row.py` built the fix plan's path from that constant (`"{state_dir}/" + REVIEWS_DIRECTORY + "/{branch}_fix_plan"`). Moving the path into `branch_artifacts.py` dropped the import and wrote the name out as a literal, so the package now spells it in two places. The values agree today, so nothing fails.

**Rule.**
- `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: a record's fixed directory name is a module-level `Final` constant in the module that reads or writes it, "and other modules import them from there".
- `.claude/context/conventions.md` → `## Configuration is the source of truth, and it is read at run time`: "Import a shared constant from its owner, never retype it".

**Fix.** In `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py`:

- import the owner: `from devscene_flow_host.records.review_rounds import REVIEWS_DIRECTORY`. `review_rounds.py` imports only the standard library, so there is no cycle;
- build the template from it: `REVIEW_FIX_PLAN: Final = "{state_dir}/" + REVIEWS_DIRECTORY + "/{branch}_fix_plan{suffix}"`.

The constant's value does not change, so no importer and no expected value in `devscene-flow-host/tests/test_branch_artifacts.py` changes. Leave `FIX_ITEM_REVIEWS` as it is: no other module owns its directory name.

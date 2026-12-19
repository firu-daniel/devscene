### 2. Share one machine-path cleaner between the digest and docs-survey steps

**Site:** `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py` → `DocsSurveyExecutor._cleaner` (*"roots = frozenset(os.listdir("/"))"*).

**Problem.** `.claude/context/conventions.md` → `### Where a new responsibility goes` says: *"Before adding a copy of anything, grep for it, and import the owner instead"*. `_cleaner` is a second copy of `devscene-flow-host/src/devscene_flow_host/host/clarification_digest_step.py` → `_cleaner`: the same `machine_needles` call with a discarded log, the same `os.listdir("/")` roots, and the same `rewrite_machine_paths` then `scrub_absolute_paths` order. The new copy adds only `one_line` before and `.strip()` after. Both clean agent or user text before it is committed, so a later change to the cleaning has to be made in both places.

`.claude/context/devscene-flow-host.md` → `## Shared code and constants` names the home for such a helper: *"A record writer's standard-library helpers live in `devscene_flow_host.records`"*, where `machine_needles`, `rewrite_machine_paths` and `scrub_absolute_paths` already are.

**Why this is a Should Fix.** The two copies give correct results today, so no observable wrong result can be named.

**Fix.**

1. Add to `devscene-flow-host/src/devscene_flow_host/records/machine_paths.py` a function `machine_path_cleaner(*, worktree: str, main_repo: str, home: str | None) -> Callable[[str], str]`. Its body is the shared part: build the needles with the log discarded, read the names directly under `/` once, and return the function that applies `rewrite_machine_paths`, then `scrub_absolute_paths` with those `roots`. State it in that module's docstring.
2. In `host/clarification_digest_step.py`, replace `_cleaner` with a call to it.
3. In `host/docs_survey_dispatch.py`, have `_cleaner` build the shared function and return `lambda text: clean(one_line(text)).strip()`, so the flattening still comes first.
4. Remove the imports each module no longer uses, `os` among them where nothing else needs it.
5. Add a case for the new function to `devscene-flow-host/tests/test_machine_paths.py`: a path under the worktree, one under the main checkout, one under the home directory, and another absolute path, each with its expected text written as a literal. The existing cases of the two steps stay as they are.
6. Name the function beside its siblings in the `records` row of `devscene-flow-host/README.md`.

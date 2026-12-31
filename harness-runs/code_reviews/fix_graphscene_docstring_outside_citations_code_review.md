# Code Review: fix_graphscene_docstring_outside_citations

## Context

**Branch:** `fix_graphscene_docstring_outside_citations`
**Date:** 2026-12-31
**Reviewed:** the whole branch diff against `origin/dev`: the three engine module docstrings (`breaker.py`, `safety.py`, `set_execution.py`), the two facade test headers, the new `graphscene/tests/test_outside_citations.py`, `graphscene/README.md`, and the two `treeGuards` entries in `devscene.config.json`. 9 run-artifact files excluded from the reviewed diff.

Under `graphscene/src/` only docstring text changes, so behaviour is unchanged, and the reasons the docstrings now state agree with the rules they sit beside. The new test file was run on its own and passes (13 passed); the full suite is the Run gates phase's. The Pass 0 sweep had no hits (exit 0), so none became a finding. The branch adds no exported symbol under a `src/` tree. `phases.parity` is `false`, so no parity check applies. No per-unit review files exist at the root the dispatch names, so there was nothing to carry over. No planning round recorded an incidental finding, and no task file records an assumption. The two findings below are what is left.

Layer `general`, clean: both tree-guard entries land with the test, `test` is spelled as the single-file command's argument, `covers` matches the two trees the test reads, and each glob holds only files of the layer whose command runs the test.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Reword the two uncovered-case bullets in `test_execution_rules.py` so they stand on their own _(layer: graphscene)_
2. [ ] **Finding 2** — Flag an outside path in angle brackets or before an ellipsis _(layer: graphscene)_

## Should Fix

### 1. `test_execution_rules.py` still names the lettered cases and the `<ask>` park of the retired suite
→ [finding_1.md](fix_graphscene_docstring_outside_citations_code_review/finding_1.md)

### 2. The scanner misses an outside path wrapped whole in angle brackets or followed by an ellipsis
→ [finding_2.md](fix_graphscene_docstring_outside_citations_code_review/finding_2.md)

# Skeptic Review: fix_graphscene_docstring_outside_citations

## Context

**Branch:** `fix_graphscene_docstring_outside_citations`
**Date:** 2026-12-31
**Reviewed:** the whole branch diff against `origin/dev`: three engine module docstrings, two facade test headers, the new `graphscene/tests/test_outside_citations.py`, `graphscene/README.md` and the two `treeGuards` entries in `devscene.config.json`. 13 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (2 findings, both fixed) and the architecture review (no findings); `phases.parity` is `false`, so there is no parity review.

One net-new finding: the new scanner still misses an outside path at the edge of a bold phrase. The rest held up. The reasons `set_execution.py` and `breaker.py` now state match `execute_set`, `AttemptBook` and `UndeliveredBreaker`; the passages of `docs/flow-graph-walker.md` that mention the three-set limit give no reason for the number, as the plan claims; only docstring text changes under `graphscene/src/`; a search of the package's Python files found no remaining citation of an outside document; and the two `treeGuards` entries, checked by reading against `.claude/context/conventions.md` → `## The testing bar`, hold: `test` is spelled as the single-file command's argument, and the two `covers` globs span the trees `scan` reads.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Flag an outside path at the edge of a bold phrase _(layer: graphscene)_

## Should Fix

### 1. The scanner misses an outside path at the edge of a bold phrase
→ [finding_1.md](fix_graphscene_docstring_outside_citations_skeptic_review/finding_1.md)

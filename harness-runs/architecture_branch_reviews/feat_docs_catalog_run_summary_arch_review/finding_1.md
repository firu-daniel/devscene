### 1. Give the two run scopes one reader of a file's text at a commit

**Site:** `devscene-run-report/src/devscene_run_report/records/docs_catalog_scope.py` → `CatalogScope._text` (`held = committed_file(self.repo_root, rel, commit=commit)`), with its `_texts` cache and `_HEAD` constant. The original is `devscene-run-report/src/devscene_run_report/records/review_round_scope.py` → `RoundScope._text`.

**Grade:** Should Fix

**Problem.** The new `CatalogScope` carries its own copy of `RoundScope`'s committed-text reader: the same `(commit, rel)` cache, the same `committed_file` call, the same `""` for a file the commit does not hold, and the same `RecordError` text, `… at <commit>: not UTF-8 text`. `text_now` and `_HEAD` are copied with it. Both classes are in the same package and the same `records` layer, so nothing prevents sharing.

Rule: `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"* and *"Before adding a copy of anything, grep for it, and import the owner instead"*.

It is not a Must Fix, because both copies behave the same today.

What each scope decides stays where it is. `RoundScope` alone decides where a round starts, and `CatalogScope` alone decides which commits are a docs catalog run's own. Only the text reading is shared.

**Fix.**

- [ ] Add `devscene-run-report/src/devscene_run_report/records/commit_texts.py` with a class `CommitTexts`, constructed with `repo_root: Path`. Its method `at(commit: str, rel: str) -> str` holds the body and cache of today's `_text`, with the error message unchanged. Put the `HEAD` constant there as a public `Final`, `HEAD`. Its docstring states *"The rule:"* (each file is read once per commit; `""` where the commit does not hold it; a `RecordError` where it is not UTF-8) and *"Deliberately not covered"* (uncommitted work).
- [ ] In `CatalogScope`, replace `_texts` and `_text` with one `CommitTexts`. `text_after`, `text_before` and `text_now` call it with the same commits as today. Remove the local `_HEAD` and any import left unused.
- [ ] In `RoundScope`, do the same for `_texts`, `_text` and `_HEAD`. `_range`, `text_at_start` and `text_now` call the shared reader.
- [ ] Add `devscene-run-report/tests/test_commit_texts.py`, opening with *"The rule this file exists to enforce"*, over a repository planted under `tmp_path` through `repo_fixtures`. Cases: a file the commit holds, a file it does not hold (`""`), and a non-UTF-8 file with the exact `RecordError` text.

No public name of either scope changes, so their callers do not change.

### 2. List a branch's merged test-round indices through their owner

**Site:** `devscene-run-report/src/devscene_run_report/records/review_round_phases.py` → `_Round._merged_indices`, the regular expression `(?:_([0-9]+))?/` over `QA_REVIEW_FOLDER` and `QA_REVIEW_INDEX_FILENAME`.

**Rule:** `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"*, and before adding a copy of anything, grep for it and import the owner instead. `.claude/context/devscene-run-report.md` → `## What it may depend on`: a name this package needs is made reachable from `devscene_flow_host.records` first.

**Problem:** `devscene-flow-host/src/devscene_flow_host/records/ui_test_rounds.py` *"names the files of a round"*. Its private `_round_files` already lists each round folder's files at a commit, by round number, spelled as `test_round_folder` spells it. The new `_merged_indices` writes that listing a second time in the run report, with a looser pattern: `[0-9]+` also accepts `_0`, `_1` and `_02`, where the owner accepts only `_2` and up. The task run's reader, changed on this same branch, does use the owner (`merged_index_path`, `test_round_folder`). The harness writes no folder spelled the loose way, so no wrong result was found and this is a Should Fix.

**Fix:**

- **`devscene-flow-host`:** in `records/ui_test_rounds.py`, add `merged_indices(repo_root: Path, state_dir: str, branch: str) -> tuple[str, ...]`. It returns the repo-relative merged index of every round folder that has one at `HEAD`, newest round first. Build it from `_round_files(repo_root, state_dir, branch, "HEAD")`, keeping the numbers whose files include `QA_REVIEW_INDEX_FILENAME`, in descending order, each through `merged_index_path`. State it in the module docstring's rule.
- Add cases to `devscene-flow-host/tests/test_ui_test_rounds.py`, with literal expected paths: rounds 1, 2 and 10 come back as 10, 2, 1; a folder with no merged index is left out; an index only on disk is left out; a `_1` or `_02` folder is left out; none gives `()`.
- **`devscene-run-report`:** in `records/review_round_phases.py`, delete `_merged_indices` and iterate `merged_indices(self._root, self._state_dir, self._branch)` in the QA reader. Remove the imports this leaves unused (`committed_files`, `QA_REVIEW_INDEX_FILENAME`). `_qa_folders` stays: it reads the round's changed paths, a different question.

**Verification:** `devscene-flow-host/tests/test_ui_test_rounds.py`, which this fix edits, passes. `grep -n "QA_REVIEW_INDEX_FILENAME\|committed_files" devscene-run-report/src/devscene_run_report/records/review_round_phases.py` returns nothing. The configured typecheck passes.

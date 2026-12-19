### Task 5 — Read the run summary's docs line from the target list

**Goal:** Make the run summary's **Docs** line tell apart documents written, targets skipped with their causes, and a survey that found nothing to write, by reading the committed target list instead of counting `docs: ` commits.

**Depends on:** Task 4, which adds `DOCS_TARGETS = "{state_dir}/docs_catalog/{branch}_doc_targets.md"` to `devscene_flow_host.records.branch_artifacts`; and Task 2, which defines the file in `plugin/instructions/docs_phase_instructions.md`.

**The format this task reads:**

```
# Documentation targets — <branch>

## Survey — task
- surveyed: <full commit id>
- result: targets
- [x] `search-panel` · update · docs/features/search-panel.md
  - reason: <one line>
  - hints: <one line, or empty>
- [-] `search-history` · new · docs/features/search-history.md
  - reason: <one line>
  - hints: <one line>
  - cause: <one line>

## Survey — user_review round 1
- surveyed: <full commit id>
- result: none
- reason: <one line>
```

A section ends at the next `## ` heading or the end of the file. `[ ]` is an open target, `[x]` a written document, `[-]` a skipped target with a `cause:` line. An entry's path is repo-relative, except that a `[-]` entry for a missed document that names no single file has the literal path `none`, with empty hints:

```
- [-] `search-filters` · update · none
  - reason: reported as missed by the review of search-panel
  - hints:
  - cause: no single document named search-filters
```

That entry is valid and counts as a skipped target like any other. The summary reports the task run, so it reads the `## Survey — task` section alone.

### Targets

- `devscene-run-report/src/devscene_run_report/records/docs_targets.py` (new)
- `devscene-run-report/src/devscene_run_report/records/task_run_phases.py`
- `devscene-run-report/src/devscene_run_report/render/run_summary.py`
- `devscene-run-report/tests/test_docs_targets.py` (new)
- `devscene-run-report/tests/test_task_run_phases.py`
- `devscene-run-report/tests/test_run_summary.py`

**Work:**

- [ ] `docs_targets.py`: frozen dataclasses and one reader.
  - `SkippedTarget(slug: str, cause: str)`; `DocsTargets(written: int, skipped: tuple[SkippedTarget, ...], open: int)`; `NothingToDocument(reason: str)`; `NoDocsTargetList()`.
  - `read_docs_targets(repo_root: Path, state_dir: str, branch: str) -> DocsTargets | NothingToDocument | NoDocsTargetList` reads the file at `HEAD` with `devscene_flow_host.records.git_tracked` → `committed_text`. `NoDocsTargetList` when `HEAD` holds no such file or the file has no task section.
  - Raise a `RecordError` naming the path and the problem when the task section has no `- result:` line or an unknown value, a line opening `- [` is not a valid entry (a `[-]` entry with the path `none`, and any entry with empty hints, are valid), a `[-]` entry has no cause, or `result: none` has no reason.
  - The docstring states its rule and what it leaves out, names `docs_phase_instructions.md` as the writer of every line form, and says no bash reader exists. This module does not import `task_run_phases.py`.
- [ ] `task_run_phases.py`: `docs()` keeps its ledger gate, then returns `read_docs_targets(...)`. `DocsFact` becomes `Unreadable | Unresolved | Skip | DocsTargets | NothingToDocument | NoDocsTargetList`. Remove `NoDocsCommit`, `DOCS_SUBJECT_PREFIX` and the `read_branch_commits` import. `Written.path` was `None` only for docs, so it becomes `str`; drop what handled `None`. Correct the module docstring's docs arm and its *"Deliberately not covered"* entry.
- [ ] `run_summary.py` → `_docs`, each result passed through `one_line`:
  - `DocsTargets`: `<n> document(s) written`, then when there are any `; <n> target(s) skipped — <slug> — <cause>, <slug> — <cause>`, then when there are any `; <n> target(s) left open`.
  - `NothingToDocument`: `nothing to write — <reason>`.
  - `NoDocsTargetList`: `no target list for this run on the branch — the docs phase ended before its survey was committed; the cause is in the run log`.
- [ ] `test_docs_targets.py`: the header rule; one case per form against a planted, committed list written as literal text; a list with both a task and a user-review section, reading the task one; a list with only a user-review section; a `[-]` entry with the path `none` and empty hints, returned as a `SkippedTarget` with its cause; an uncommitted list, which is `NoDocsTargetList`; and one case per `RecordError`.
- [ ] `test_task_run_phases.py` and `test_run_summary.py`: replace the `docs: ` commit and `NoDocsCommit` cases. Cover `Dd` `[x]` with a list, `docs: ` commits with no list, a malformed list leaving only the docs field `Unreadable`, and the literal expected line for each form, `0 document(s) written` with a skipped target included.

**Verification:**

- These pass: `bash scripts/python-service.sh --package devscene-run-report test tests/test_docs_targets.py`, and the same command for `tests/test_task_run_phases.py` and `tests/test_run_summary.py`.
- `grep -rn "NoDocsCommit\|DOCS_SUBJECT_PREFIX\|doc commit(s)" devscene-run-report` prints nothing.
- With `phases.docs` off, the line still reads `not enabled (authority: …)`, as before.
- The planted text in the tests matches the format shown in `plugin/instructions/docs_phase_instructions.md`.

**Deviations from plan:**

- **Assumption:** an entry line under `result: none` is ignored, not a `RecordError`: the plan names no error for it and the writer's format rules it out; reversible, as it is one branch of `read_docs_targets`.

### Task 2 — Read what a docs catalog run's own commits added to a file

**Goal:** Give the docs catalog readers one boundary: which commits of a branch are the run's own, and which lines those commits added to a register every branch shares.

**Where this task stops.** It returns values and decides no wording and no fact. Task 3 turns them into the section's facts.

**Why this boundary holds.** Every commit of a docs catalog entry carries the branch's checklist, whichever engine made it: the driver's `docs-catalog-document` commit always stages it, and `plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Per-entry loop`, step 6, requires it of the engine session. The docs phase of a task run or a round commits `<branch>_doc_targets.md` instead, and another branch's run commits another checklist.

### Targets

- `devscene-run-report/src/devscene_run_report/records/docs_catalog_scope.py` (new) — the reader.
- `devscene-run-report/tests/test_docs_catalog_scope.py` (new) — its cases.

**Work:**

- [ ] `CatalogScope(repo_root: Path, config: HarnessConfig, branch: str)` reads nothing until asked, then reads each fact once. `commits` is, oldest first, the commits of `devscene_flow_host.records.unit_commits` → `read_branch_commits` whose `paths` name the checklist, `devscene_flow_host.records.branch_artifacts` → `DOCS_CHECKLIST`. No such commit is a `RecordError` naming the range and the checklist.
- [ ] `text_after(commit, rel)` and `text_before(commit, rel)` are the file's text at that commit and at its first parent (`<sha>~1`), and `text_now(rel)` its text at `HEAD`, through `devscene_flow_host.records.git_tracked` → `committed_file`. An absent file is `""`; bytes that are not UTF-8 are a `RecordError` naming the file and the commit.
- [ ] `added_lines(scope, rel, *, sectioned=False) -> AddedLines` reads each own commit whose `paths` name `rel`. A line counts as added when the commit holds it and its first parent does not. Blank lines and lines starting with `#` never count. With `sectioned`, a line is told apart by the `## ` heading it stands under, so the same text under two headings is two lines. `AddedLines` is a frozen dataclass: `held`, the added lines `HEAD`'s file still holds, in the order they were added and without duplicates; `gone`, how many added lines `HEAD` no longer holds.
- [ ] State the rule in the module docstring under *"The rule:"*, naming the writers of the checklist commit, with a *"Deliberately not covered"* list: a line another branch had already recorded, which the run does not add again; a merge commit, whose paths `git log` does not list; uncommitted work.
- [ ] Cases: a branch holding a task run's docs commits, a merge of another branch's register lines and this run's commits over several launches, where only this run's lines are returned; an added line removed later, counted in `gone`; one gap text under two headings; a register absent, and one not UTF-8; a branch with no checklist commit.

**Verification:**

- `bash scripts/python-service.sh --package devscene-run-report test tests/test_docs_catalog_scope.py` passes. Every repository is planted under `tmp_path` through `tests/repo_fixtures.py` → `git`.
- The new module imports only the standard library, `devscene_flow_host.records` and `devscene_run_report.records`.

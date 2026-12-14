### Task 15 — Read unit commits and review rounds from committed files

**Goal:** Give the closing step its two readers: the branch's unit commits with their records, and the rounds a review folder holds.

**The commit forms read here.** A unit's subject is `<prefix>: <unit label>`, then ` — <title>` when one fits. Its body holds at most one record line: `record disposition of <token> — <cause>`, `mark <token> already passing — <cause>`, or `mark <token> done — <staged set>` (`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_unit_label`, `ucl_body_record`).

**Where this task stops.** These modules return values and decide nothing. Which condition a value meets is Task 16's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/unit_commits.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/round_files.py`
- `devscene-flow-host/tests/test_unit_commits.py` (new)
- `devscene-flow-host/tests/test_round_files.py`

**Work:**

- [ ] **The commit reader.** `read_unit_commits(repo_root, default_branch) -> tuple[UnitCommit, ...]`, oldest first, over `origin/<default_branch>..HEAD`, or `<default_branch>..HEAD` when git does not know the first. It runs one fixed argument vector with no shell and separators no message can hold, as `records/git_tracked.py` runs git. `UnitCommit` is frozen: `sha` (short), `label` (`Task 3`, `Code review finding 2`, …), `disposition` (the cause, or `None`), `index_only` (the staged set, or `None`), and `paths` (the changed files).
- [ ] **What it keeps.** Only the labels a task run's driver can make: `Task`, `Parity review finding`, `Architecture review finding`, `Code review finding`, `Skeptic review finding` and `Test fix`, each with its id. A `User review finding` belongs to another engine and is left out, as is every commit with no unit label. A record's first word matches in any case and the rest exactly.
- [ ] **Failures.** Both ranges unknown to git, and output that is not UTF-8, are each a `RecordError` with a one-line message.
- [ ] **The round readers**, in `round_files.py`. Each takes the files the caller selected and never lists a folder, so the caller decides that only committed files count. Each ignores a path whose name is not `review_<n>.md`, and no files give `()` or `0`:
  - `review_numbers(files: Sequence[Path]) -> tuple[int, ...]`, the sorted distinct `<n>`;
  - `must_fix_count(files: Sequence[Path]) -> int`, how many carry the line `## Must Fix`;
  - `fail_verdict_count(files: Sequence[Path]) -> int`, how many have the `review_verdict` `FAIL`.

  The existing `fail_count(folder)` and its caller in `host/printed_reads.py` stay as they are.
- [ ] **The tests**, over a `git init` repository under `tmp_path`: each label kept; each record form, in both cases of its first word; a subject whose title was cut; a title that contains ` — `; a commit with no record; the fallback range; each failure's exact message. For the round readers: a gap in the numbers, two folders' files sharing a number, a file without the heading, a `PASS` beside a `FAIL`, a name that is not a review file, no files, and a review file on disk that was not passed, which no reader counts.

**Verification:**

- `tests/test_unit_commits.py` and `tests/test_round_files.py` pass.

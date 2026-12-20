### Task 6 — Commit a user-review fix under its severity's commit type

**Goal:** Let the loop's commit carry the commit type a Should Fix needs, and let the loop tick `R3`.

**Depends on:** Task 1, which has the fix-plan writer put `**Commit type:** refactor` or `**Commit type:** chore` on a line of its own in each Should Fix finding file. Task 5, which last changed `host/entry_loop.py`.

The commit wrapper works out the type from the finding's severity: `fix` for a Must Fix, `chore` for a Nice to Have. For a Should Fix it refuses the commit unless it gets `--prefix refactor` or `--prefix chore`, and for any other severity it refuses the flag (`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_unit_prefix`). The severity is the index section the finding's `### <K>. <title>` pointer sits under (`ucl_severity`).

**Where this task stops.** It adds the option to the loop. The row that turns it on is Task 9's, through `LoopRow.severity_prefix`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/fix_severity.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`
- `devscene-flow-host/tests/test_fix_severity.py` (new), `test_commit_points.py`, `test_entry_loop.py`

**Work:**

- [ ] `records/fix_severity.py`: `read_fix_severity(index: Path, finding_id: str) -> Literal["must", "should", "nice"] | None` reads as `ucl_severity` does, and its docstring names that reader. `read_commit_type(detail: Path) -> Literal["refactor", "chore"] | None` reads the first line that is exactly one of the two forms above, a trailing CR stripped; no bash reader of it exists. In both, a missing file or text that is not UTF-8 is a `RecordError` whose one-line message names the file and the cause.
- [ ] `records/ledger.py`: `FIX_IMPLEMENTATION_ENTRY: Final = "R3"`. `commit_points.py`: `flip_ledger_entry` accepts it, its error message and docstring naming it; `commit_unit` takes `prefix: str | None = None` and passes `--prefix <prefix>` only when it is given.
- [ ] `entry_loop.py`: `LoopRow` gets `severity_prefix: bool = False`. When it is `True`, `commit_entry` reads the entry's severity from the index. Only for `should` does it pass a prefix: the detail file's commit type, or `chore` when the file states none.
- [ ] When a Should Fix states no type, the fix's progress line ends with the clause `commit type not stated: chore`.
- [ ] Tests: one case per severity with the exact wrapper arguments, the missing line, and a row with `severity_prefix` `False` whose arguments are unchanged. In `test_fix_severity.py`, for `read_fix_severity` and for `read_commit_type`: a missing file and a file that is not UTF-8, each asserting the whole `RecordError` message.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_severity.py`, and the same for `tests/test_commit_points.py` and `tests/test_entry_loop.py`, pass.
- No path passes `--prefix` for a Must Fix or a Nice to Have, since the wrapper refuses it there.

**Deviations from plan:**

- `devscene-flow-host/README.md` is not a listed target; its `records` row in `## The layers` lists every reader, so the two new readers were added there.

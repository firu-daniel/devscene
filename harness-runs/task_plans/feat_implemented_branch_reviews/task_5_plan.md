### Task 5 — `flip_ledger_entry` takes the review entries; `commit_review_file` commits an index with its tick

**Goal:** The two commit-point primitives the review rows call: a ledger flip that accepts `A1.5g`, `A1.5f`, `A2g` and `A2f`, and the review-index commit that carries the generating entry's tick in the same commit — `commit-on-branch.sh --unit review_plan_file --plan <index> --flip <id>`, the form the wrapper already takes (`cli/templates/scripts/commit-on-branch.sh` → its usage line for `review_plan_file`).

**Depends on:** Task 4 — `records/ledger.py` exports `PARITY_REVIEW_ENTRIES == ("A1.5g", "A1.5f")` and `ARCHITECTURE_REVIEW_ENTRIES == ("A2g", "A2f")`.

**Story-wide constraint this task acts on.** One dispatch per node; the work and its tick land in one commit: a FAIL's index commit carries the `*g` tick. A clean PASS's flips are plain `ledger-flip` commits with no artifact — those use `flip_ledger_entry` then the existing `commit_artifact(…, "ledger-flip", entry=…)`.

**Where this task stops.** Which node calls these, and how a result routes, are Task 7's (`host/entry_loop.py` → `commit_review`, `flip_review_entry`). The wrapper is unchanged.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/tests/test_commit_points.py`

**Work:**

- [ ] `_FLIPPABLE_ENTRIES` becomes `(*PLANNING_ENTRIES, IMPLEMENTATION_ENTRY, *PARITY_REVIEW_ENTRIES, *ARCHITECTURE_REVIEW_ENTRIES)`, imported from `records/ledger.py`; the refusal reads `flip_ledger_entry takes P1, P2, P3, A, A1.5g, A1.5f, A2g or A2f, not '<entry>'`. Every other rule of `flip_ledger_entry` is unchanged — `[x]` or `[-]` leaves the file untouched and returns `False`.
- [ ] Add `async def commit_review_file(wrapper: Path, worktree: Path, *, plan: str, flip: str) -> CommitResult`: argv `bash <wrapper> --repo <worktree> --unit review_plan_file --plan <plan> --flip <flip>`, never `--push`, sharing `_run_wrapper` (its child, return-block read and exit mapping), the messages naming `--unit review_plan_file`.
- [ ] Update the module docstring: `flip_ledger_entry`'s entry list, and a `commit_review_file` bullet in the shape of `commit_unit`'s; the *"Deliberately not covered"* item on which step owes which artifact names `host/entry_loop.py` → `commit_review` beside `flip_row_entry`.
- [ ] `tests/test_commit_points.py`, in the suite's existing style (read how it plants a wrapper and records argv): `flip_ledger_entry` flips `- [ ] A2g.` to `- [x] A2g.` keeping the rest of the line, leaves a `- [-] A1.5g.` untouched returning `False`, and the refusal for `B` carries the new literal; `commit_review_file` passes exactly the argv above and maps exit `0`, `3`, `4` and `5` as `commit_unit` does.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_commit_points.py` passes.
- `commit_review_file`'s argv carries no `--push` and no `--id`.

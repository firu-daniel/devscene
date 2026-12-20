### Task 7 — Write a round's ledger, and replace an older one

**Goal:** Let the flow host render the user-review ledger and replace the ledger of a task run or an older round with it, keeping the screening records.

**Depends on:**

- Task 2: the user-review engine's template block in `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, with `RU` between `R3` and `R4`.
- Task 6: `active_review_round(repo_root, state_dir, branch) -> int | None` in `records/review_rounds.py`; and in `records/ledger.py`, `read_ledger_header(…) -> LedgerHeader | None` with the fields `engine` and `round_number`, `read_screened_lines(…) -> tuple[str, ...]`, and the constants `TASK_ENGINE` and `USER_REVIEW_ENGINE`.

**Where this task stops.** It writes the file. The graph function that calls it, and the commit, are Task 8's. The task engine's creation and its output stay byte-identical.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/ledger_templates/user_review.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py`
- `devscene-flow-host/tests/test_ledger_creation.py`

**Work:**

- [ ] `user_review.md`: the user-review block of §1.3, line for line, with one trailing newline. Add its row to `LEDGER_TEMPLATE_FILES`.
- [ ] Seeds: `SEEDED_BY_PHASE["user_review"]` is `{"qa": ("RU", "R4")}`, and `SEEDED_BY_REMOTE["user_review"]` is `{"qa": ("R4",)}`. A headless round never seeds `RU` `[-]`.
- [ ] `render_ledger` takes `round_number: int | None = None` and `screened: Sequence[str] = ()`. It fills the header's `<n>` and puts the screened lines, as given, straight after the `R0` line, with `R0` left `[ ]`: the screen marks it later. A `user_review` render with no round number is a `ValueError`.
- [ ] Two functions:
  - `holds_active_round(repo_root, state_dir, branch) -> bool`: true only when a ledger exists, its engine is `user_review` and its round is the active round. A missing ledger, an unreadable header or no review file is `False`.
  - `write_round_ledger(repo_root, state_dir, branch, *, phases, remote_skipped, digest) -> bool`: `False`, touching nothing, when `holds_active_round`. Otherwise it writes the active round's ledger and returns `True`, carrying over every screened line of the ledger it replaces. It replaces the file atomically, as `create_ledger` writes it. The settings recorded are this launch's, never the old ledger's. It raises `RecordError` and leaves the file as it is in three cases: no review file, an existing ledger whose header cannot be read, and a ledger of a newer round than the newest review file.
- [ ] Tests: the template equals the §1.3 block. `phases.qa` off seeds `RU` and `R4`; `qa` on with a remote skip seeds `R4` alone; `qa` on with no skip seeds neither. A task ledger and an older round are replaced with their screened lines kept once each. The same round stays byte-identical, even when the configuration and the skip have changed. Each of the three errors leaves the bytes alone.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ledger_creation.py` passes, with the task engine's cases unedited apart from a shared helper.
- `bash scripts/python-service.sh --package devscene-flow-host lint` and `… typecheck` pass.

### Task 3 — Read the test rounds a branch holds

**Goal:** One reader says from the branch's files which test round a run is in, which tests are open, and whether a failed round's findings still wait for their fixes. So a run that was cut off, or whose tests a session began from its instructions, goes on from the right place.

**The files, as the session's steps leave them today.**

- The UI-test plan index is `records/branch_artifacts.py` → `UI_TEST_INDEX`. Its readiness entries read `N. [ ] **Test N** — …`.
- Round 1's folder is `QA_REVIEW_FOLDER`; round `n` from 2 on appends `_<n>`.
- In a folder, `qa_review_0.md` is the round's merged index, which exists only for a failed round. `qa_review_0_t<T>.md` is test `T`'s own index, and `finding_t<T>_<M>.md` are its findings.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ui_test_rounds.py` (new)
- `devscene-flow-host/tests/test_ui_test_rounds.py` (new)

**Work:**

- [ ] Path functions, each answering a repo-relative path: `test_round_folder(state_dir, branch, number)`, `merged_index_path(state_dir, branch, number)` and `test_index_path(state_dir, branch, number, test)`.
- [ ] `read_test_round(repo_root, state_dir, branch) -> TestRound`, a frozen dataclass:
  - `has_plan`: whether the UI-test index is a file on disk;
  - `open_tests`: the ids of its open `Test` entries as `int`, in index order;
  - `failed`: how many rounds from 1 on, without a gap, have a merged index in `HEAD`;
  - `fixing`: the path of the last such index while `HEAD`'s copy has an open entry, else `None`;
  - `number`: `failed` while `fixing` is set, else `failed + 1`.
- [ ] `fixes_started(repo_root, index) -> bool`: whether `HEAD`'s copy of a merged index has an entry that is ticked.
- [ ] The module docstring: its rule, that no bash reader exists, that ticks come from the file on disk and rounds from `HEAD`, and that taking back a tick no commit holds is the caller's.
- [ ] The suite, over planted git repositories under `tmp_path`: no plan; no round; a merged index that is only on disk, which is no round; one with an open entry; one with none; a third round after two; a gap in the numbers. An index with no readiness section and an entry whose id is no number are each a `RecordError` with its exact text.

**Verification:**

- For a branch on which today's session committed round 1's merged index and fixed one of two findings, `number` is 1, `fixing` names that index and `fixes_started` is true.
- The module imports nothing from `host` and nothing of `graphscene`.

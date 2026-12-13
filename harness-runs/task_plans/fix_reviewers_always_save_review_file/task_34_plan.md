### Task 34 — Plant a clean index for every ticked review in the run-driver suites

**Goal:** The three suites that drive the whole task table over an already-resolved ledger plant the saved index each ticked review now always has, and the walk suite's `no-findings-file` case reaches the driver's own check under the reviewer's new schema.

**Depends on:** Task 7 — `plugin/schemas/architecture-reviewer.return.json` requires `findings_file` on `PASS`, a string with `minLength` 1.

**Ships before Task 22.** Today a ticked review with no index on disk reads as a clean pass, and these suites rely on it. Task 22 deletes that reading and makes the same state a `RecordError`. An index with no entry already reads as finished today, so the planted indexes hold before Task 22 and after it. Since Task 7, one case of `test_run_driver_walk.py` fails, `no-findings-file`; this task repairs it, and from then on the three suites pass before Task 22 and after it. This task changes nothing under `devscene-flow-host/src/`.

**The state planted today.** Each suite's ledger marks `A2g`, `A2f`, `Bg`, `Bm`, `C`, `C2g`, `C2m` and `C2f` `[x]` and its `_plant_repo` plants no architecture, code or skeptic review index. `A1.5g` and `A1.5f` are `[-]`, which is decided before any index is read, so the parity review needs none.

### Targets

- `devscene-flow-host/tests/drive_scripts.py`
- `devscene-flow-host/tests/test_run_driver_command.py`
- `devscene-flow-host/tests/test_run_driver_walk.py`
- `devscene-flow-host/tests/test_run_driver_control.py`

**Work:**

- [ ] `drive_scripts.py`: add `CLEAN_REVIEW_INDEX`, a literal holding an H1, `## Context` with one line, then `## Phase 2 Readiness — Ordered Fix List` with the one line `No findings.` and no entry. Add `plant_clean_review_indexes(root: Path, branch: str) -> tuple[str, ...]`, which writes it at these three paths, creating the folders, and returns the paths relative to `root`. `<stateDir>` is read from the planted `devscene.config.json`, as `plant_finished_story_index` reads it:
  - `<stateDir>/architecture_branch_reviews/<branch>_arch_review.md`
  - `<stateDir>/code_reviews/<branch>_code_review.md`
  - `<stateDir>/skeptic_reviews/<branch>_skeptic_review.md`

  State the helper in the module docstring beside `plant_finished_story_index`, with its reason: a ledger that marks a review resolved has that review's index committed.
- [ ] `test_run_driver_command.py`: `_plant_repo` calls the helper after `plant_finished_story_index`.
- [ ] `test_run_driver_walk.py` and `test_run_driver_control.py`: `_plant_repo` calls the helper before its `git add`, and adds the returned paths to that call, so the indexes are in the seed commit. The story index stays planted by the fake wrapper's `task-plan` call: planning reads one that exists earlier as a plan already written. In both ledger literals, the `A1.5g`, `A1.5f`, `A2g` and `A2f` texts drop the *"no file written"* and *"or no index, the review having passed clean"* wording: `(index committed, with or without findings)` for the two `g` entries, `(findings index all [x], or listing none)` for the two `f` entries. Marks, ids and spacing stay.
- [ ] `test_run_driver_walk.py` → `test_a_session_the_driver_cannot_take_is_held_while_its_siblings_finish_then_parks`, case `no-findings-file`: today it deletes `findings_file` from the fake's copy of the schema, so the fake returns a `PASS` without the field. The driver reads the shipped schema, which since Task 7 refuses that return before the executor's own check runs.
  - Script the case's `entries` as `[{"return": {"outcome": "PASS", "findings_file": " "}}] * 3`. One space meets `minLength` 1, and `host/session_stream.py` → `_detail` reads a blank value as absent, so `host/planning_executor.py` → `_check` still refuses it. The expected reason stays `PASS carries no findings_file`.
  - Delete `_omit_pass_findings_file`. No case then passes an `edit`, so remove that parameter from the parametrize names, every case's values and the test's signature, with the `fake_plugin_edit=edit` argument. `_drive` keeps `fake_plugin_edit`: the withheld-tool case uses it.
  - In the module docstring, the gate `PASS` whose return *"omits the `findings_file` the round needs"* becomes one whose schema-valid `findings_file` is blank.
- [ ] Update the three suites' docstrings where they describe the planted ledger: the three ticked reviews each have a clean index on disk. No case's expected result changes, the `no-findings-file` case's reason included: the hand-off stays `next: E`, and every `phase …: resolved` line stays.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_command.py`, and the same with `tests/test_run_driver_walk.py` and `tests/test_run_driver_control.py`, pass.
- In the `test_run_driver_walk.py` run, the `no-findings-file` case parks on `PASS carries no findings_file`, not on `the return fails its schema: `.
- `git grep -n "_omit_pass_findings_file" -- devscene-flow-host` returns no hit.
- `git grep -nE "no file written|passed clean" -- devscene-flow-host/tests/test_run_driver_walk.py devscene-flow-host/tests/test_run_driver_control.py` returns no hit.
- Every `*g` entry a suite's ledger marks `[x]` has an index planted at its row's path.

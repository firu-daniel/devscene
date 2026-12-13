### Task 27 — Drive the skeptic review end to end on every verdict

**Goal:** Drives of the skeptic row show a clean review committed without a meta-review, only-advisory findings fixed, questions on a clean review parked and resolved both ways, and each resume point.

**Depends on:** Tasks 19, 20, 22 and 23 (the host) and Task 24 — the fake reviewer saves a clean index on `PASS` at `generate`, whose prompt carries `index_path:`. The answer prompt is one `Adjust the skeptic-review index …` line with no such line, so a script for `answer` or `revise` names `index_path` in `return` and the index text in `writes`.

### Targets

- `devscene-flow-host/tests/test_skeptic_review_drive.py`

**Work:**

- [ ] **Clean, no questions.** The wrapper calls are `--unit review_plan_file … --flip C2g`, then the `C2m` and `C2f` flips. The index is in the first commit, only the skeptic ran, the narration ends `passed with no findings; nothing to fix`, and the drive hands off `E`. A second drive runs no session. A drive stopped (`STOP` planted from the narrator) on the review's commit line resumes by ticking `C2m` and `C2f`, with no reviewer call.
- [ ] **Only advisory findings.** A `FAIL` with `must_fix_count` `0` and one Should Fix reaches `meta`, whose `PASS` file is in the review's commit, then one finding commit. The existing `FAIL` case keeps its assertions.
- [ ] **Clean with questions.** The index is committed with no `--flip` and pushed, the park is raised at `questions_push`, and `C2g` stays `[ ]`. Answered with nothing to add: `PASS`, the index committed with `--flip C2g` carrying its `Park answer consumed: ` line, the pair consumed, no meta-review, no implementer. Answered with a finding: `FAIL`, then `meta`, the review's commit and the finding's. These replace the two `pass_with_questions` cases that expect nothing committed.
- [ ] **A killed answer drive.** After the clean-with-questions park is answered, plant what a killed answer drive leaves: the committed index modified to list a finding and name the answer as consumed, and an uncommitted `finding_1.md`. The next drive restores the committed review, dispatches `answer` again with the same pair, and takes only that dispatch's result.
- [ ] **`PASS` over committed findings.** Keep both existing cases: an answer returning `PASS` over the committed index that lists a finding is read as `FAIL` and meta-reviewed, or parks again when it carries questions; assert the narrated `read as FAIL` line. Rewrite the module docstring, whose routes these are, and the ledger fixture's `C2g` / `C2f` texts.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_skeptic_review_drive.py` passes.
- `git grep -nE "no index to walk|no file written" -- devscene-flow-host/tests/test_skeptic_review_drive.py` returns no hit.

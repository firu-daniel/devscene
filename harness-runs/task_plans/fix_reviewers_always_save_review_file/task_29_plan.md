### Task 29 — Update the shipped ledger template and the flow host's README

**Goal:** The ledger a drive creates uses the new review-entry texts, and the package README describes the host as Tasks 19–25 left it.

**Depends on:** Task 17 — the same six lines in `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, to which this template must be byte-equal; Tasks 19–25, whose behaviour the README states.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/ledger_templates/task.md`
- `devscene-flow-host/tests/test_ledger_creation.py`
- `devscene-flow-host/README.md`

**Work:**

- [ ] `ledger_templates/task.md`, these six lines exactly, every other line unchanged:

  ```
  - [ ] A1.5g.  Branch parity review resolved (index committed, with or without findings)
  - [ ] A1.5f.  Parity findings fixed (findings index all [x], or listing none)
  - [ ] A2g.    Branch architecture review resolved (index committed, with or without findings)
  - [ ] A2f.    Architecture findings fixed (findings index all [x], or listing none)
  - [ ] C2g.    Skeptic review resolved (index committed, with or without findings)
  - [ ] C2f.    Skeptic findings fixed (findings index all [x], or listing none)
  ```

- [ ] `test_ledger_creation.py`: the expected ledger text takes the same six lines.
- [ ] README, **The per-entry loop.** and **The meta-reviewed variant.**: `PASS` and `FAIL` both go to `commit_review`; `pass_flip` and `flip_review_entry` are gone; the skeptic's `questions` covers both verdicts, and every question park follows a commit and a push, raised by `questions_push`; a review pair is consumed when `commit_review` or `commit_questions` lands after its delivery. Describe `EntryLoopExecutor`'s reading once: the saved-index checks on either verdict, then the index's entries — `PASS` over an entry read as `FAIL`, `FAIL` over none refused.
- [ ] README, the paragraph opening *"`implement`'s `prohibited` goes to `advance`"*: the unit is the index's first `[ ]` entry for every row, and an absent index is the readiness `RecordError`; `clear_stale_review` returns the review to its committed state before `generate` or `answer`; the ending line for an index with no entry is `LOOP_PASSED_LINE`.
- [ ] README, **Check 11.** and **Check 14.**: remove `flip_review_entry` from both lists and the `pass_questions` clause from the second. In the Run gates text, the gate's `PASS` needs its saved file too.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ledger_creation.py` passes.
- `git grep -nE "pass_flip|flip_review_entry|pass_questions|PASS_QUESTIONS|clean pass writes no index|no index written" -- devscene-flow-host/README.md` returns no hit.

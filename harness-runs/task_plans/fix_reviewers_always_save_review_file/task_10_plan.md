### Task 10 — Make `review-plan-reviewer` save its file on a pass and accept a review with no finding

**Goal:** The meta-reviewer saves `review_<n>.md` on every meta-review, passes whenever there is no Must Fix, and no longer fails a review merely because its readiness list is empty.

**Depends on:** Task 5 — `plugin/instructions/review_files.md`: `## The saving rule`, `## The verdict` (the meta-review follows the plan reviews' rule), `## A file with no finding` (a split index with no finding has a readiness section holding `No findings.` and no entry).

**Where an empty index reaches it.** `branch-reviewer` returns an index even when it found nothing, and a revision can drop a review's last finding. Today both are a Must Fix here (*"or one that contains no `[ ]` entries is a Must Fix"*), which would loop the author to the cap over a correct review.

### Targets

- `plugin/agents/review-plan-reviewer.md`
- `plugin/schemas/review-plan-reviewer.return.json`
- `plugin/instructions/plan_review_rounds.md` — its `## Who may cite this` roster only.

**Work:**

- [ ] `## Invocation contract`: the folder paragraph says a file is saved on every meta-review, by `review_files.md` → `## The saving rule`. Remove *"only when you have findings to write"*, the quoted caller text, and *"must not touch disk"*; keep the probe-file pointer.
- [ ] `## What to check` → the readiness bullet: a section with no `[ ]` entry is a Must Fix when the index lists a finding pointer or `findings_dir` holds a finding file, and is correct when neither does and the section has the shape `review_files.md` → `## A file with no finding` gives. Make the **Index ↔ finding correspondence** and section-order bullets agree with that shape: an index with no finding has no severity sections.
- [ ] `## Output contract`: the verdict follows `plan_review_rounds.md` → `## The verdict`. With no Must Fix the outcome is `PASS` and the file still holds any Should Fix and Nice to Have, or is the flat clean file; with a Must Fix it is `FAIL` as today. Say that Should Fix and Nice to Have are a record and do not re-dispatch the review's author. Replace *"It adds no file to the PASS branch"* with the point it makes: the guidance section changes neither the block nor the saved file.
- [ ] `### Return fields` and the schema together: `findings_file` on `PASS` and `FAIL`, required on both; `must_fix_count` stays `FAIL` only, at least 1; the `PASS` description reads no Must Fix, the file written.
- [ ] Add `${CLAUDE_PLUGIN_ROOT}/agents/review-plan-reviewer.md` to `plan_review_rounds.md`'s roster, because this definition now points at `## The verdict` there.

**Verification:**

- `git grep -nE "Do not save a file when PASS|must not touch disk|only when (it|you) (has|have) findings to write|adds no file to the PASS" -- plugin/agents/review-plan-reviewer.md` returns no hit.
- The definition states what happens with no finding, with only Should Fix and Nice to Have, and with a Must Fix.
- The missed-check rule (*"at least one finding, or an explicit clean-pass rationale"*) is unchanged: an empty review still owes that rationale in its `## Context`.

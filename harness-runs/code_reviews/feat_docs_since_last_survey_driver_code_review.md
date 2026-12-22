# Code Review: feat_docs_since_last_survey_driver

## Context

**Branch:** `feat_docs_since_last_survey_driver`. **Date:** 2026-12-23. **Reviewed:** the whole branch diff against `origin/dev`: the flow host's survey range, target-list reader and edits, docs-survey step, survey dispatch and next-target step with their suites and README, the run summary's test, and the documentation in the `cli`, `plugin` and `general` layers. 26 run-artifact files excluded from the reviewed diff. No per-unit review folder exists for this branch, so there was nothing to carry over. The planning round's one incidental finding is confirmed on the branch and is Finding 2.

The driver's range, takeover and per-document commands match `plugin/instructions/docs_phase_instructions.md`, which the branch leaves unchanged. One case does not follow the task prompt: a committed list that is not UTF-8 is not handed to the engine session (Finding 1). Run in this review, all passing: `test_docs_since_survey_drive.py`, `test_docs_since_survey_resume_drive.py`, `test_docs_survey_step.py`, `test_docs_target_edits.py`, and the flow host's lint and typecheck. A probe over a hand-resolved merge, an empty commit and a rename gave the same names from `read_survey_range` as from the command it prints. The other suites were read, not run. The Pass 0 sweep had no hits, and every new exported symbol has a caller outside its file. The implementers' recorded assumptions match the code. `phases.parity` is `false`.

- `cli`: the template README's edit keeps to what an adopter receives; no source module, script or generator changed.
- `plugin`: the one edit is in a flow document; no agent, command or instruction file changed, and no quoted literal was renamed.
- `devscene-run-report`: the added case keeps the import boundary, plants its repository under `tmp_path` and states its expected values literally.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 2** — Name the since-last-survey commands and the takeover rules in `docs/instruction-files.md` _(layer: general)_
2. [ ] **Finding 1** — Hand a committed target list that is not UTF-8 to the engine session _(layer: devscene-flow-host, general)_

---

## Must Fix

### 1. A committed target list that is not UTF-8 is ticked off instead of handed to the engine session
→ [finding_1.md](feat_docs_since_last_survey_driver_code_review/finding_1.md)

---

## Should Fix

### 2. The docs target list's change map omits the since-last-survey commands and the takeover rules
→ [finding_2.md](feat_docs_since_last_survey_driver_code_review/finding_2.md)

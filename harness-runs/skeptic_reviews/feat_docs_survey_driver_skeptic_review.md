# Skeptic Review: feat_docs_survey_driver

## Context

**Branch:** `feat_docs_survey_driver`
**Date:** 2026-12-19
**Reviewed:** the whole branch diff against `origin/dev`, adversarially: whether the new docs-survey row is reached, how it resumes, commits, puts a refused list back and hands off, and whether the driver keeps every output the engine session's survey owed. 34 run-artifact files excluded from the reviewed diff.

De-duplicated against the committed code review (3 findings) and architecture review (2 findings), all of them fixed. The parity phase is off, so there is no parity review and the parity checks were not run. The planning rounds hold no incidental findings.

**Conclusion:** the row is wired from the watcher's entry list to the engine's table, runner and resolved check, and reading the code found no path that surveys twice, commits two sections or loops without end. Two outputs of the survey's return are lost on the driver: its notes, which are the agent's only route for reporting an untrusted instruction (Finding 1), and the logged reason when there is nothing to write (Finding 2). Both were confirmed with an executed probe. The four recorded assumptions (Tasks 5, 8 and 9) match the code. The branch's test suites were not run by this review: the one attempt was refused by the session's permissions, and the Run gates phase runs them.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Log the reason when the docs survey finds nothing to write _(layer: devscene-flow-host)_
2. [ ] **Finding 1** — Report the docs survey's notes instead of dropping them _(layer: devscene-flow-host, general)_

---

## Must Fix

### 1. The driver drops the survey's `notes`, so an untrusted-instruction report is lost
→ [finding_1.md](feat_docs_survey_driver_skeptic_review/finding_1.md)

---

## Should Fix

### 2. A survey that finds nothing to write leaves no reason in the run log
→ [finding_2.md](feat_docs_survey_driver_skeptic_review/finding_2.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

These are not fixes and are not in the readiness list.

- **A survey agent that answers `phase_disabled` leaves `Dd` open.** The driver then hands off to the engine session, where every other failed survey ticks the entry and goes on. `docs/flow-graph-walker.md` → `### Phase D — the docs survey row` records the decision: a phase that never ran is never ticked.
- **A list holding only another run's section is left to the engine session.** The story plan states this case, and the driver logs it.

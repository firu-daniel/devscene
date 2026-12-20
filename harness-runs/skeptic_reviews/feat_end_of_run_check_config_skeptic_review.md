# Skeptic Review: feat_end_of_run_check_config

## Context

**Branch:** `feat_end_of_run_check_config`
**Date:** 2026-12-20
**Reviewed:** the whole branch diff against `origin/dev`, after the code-review fixes: the `endOfRunChecks` schema, model, shape check and write protection; the machine-paths check, its fix and their shared module; the test suites; this repository's own entry; and the documentation. 24 run-artifact files excluded from the reviewed diff.
**De-duplicated against:** the code review (5 findings, all fixed) and the architecture review (no finding). The parity phase is off.

One defect is left in behaviour: the fix rewrites the home directory in the middle of a longer path, which destroys that path while the check passes. It was reproduced with a probe, and the proposed fix was probed too. One documentation sentence promises a remote-job protection that linked scripts do not get; that was confirmed by reading.

The setting is wired through to its one consumer, the profile generator, and the documentation says no run applies the checks yet. The one recorded implementer assumption, on a legal path under a non-string `name`, is implemented as stated. This review ran no test suite.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Correct what `docs/config.md` says a remote job compares _(layer: general)_
2. [x] **Finding 1** — Leave a longer path that contains the home directory alone _(layer: cli, general)_

---

## Must Fix

### 1. The fix corrupts a longer path that contains the home directory, and the check then passes
→ [finding_1.md](feat_end_of_run_check_config_skeptic_review/finding_1.md)

---

## Should Fix

### 2. `docs/config.md` says a remote job refuses a change to a linked script's real file, and it does not
→ [finding_2.md](feat_end_of_run_check_config_skeptic_review/finding_2.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`.

# Code Review: fix_seatbelt_tests_credential_lstat

## Context

**Branch:** `fix_seatbelt_tests_credential_lstat`
**Date:** 2026-12-11
**Reviewed:** the whole branch diff against `origin/dev`, in two segments:

- **`cli`:** `cli/test/launch-sandboxed-gates.test.mjs`. This covers `statable`, `resolvedDir`, `canonicalAnyway`, the `denyWrite` and credential loops of `expectedSeatbeltProfile`, the new case `(sb6)` and the suite header (Task 1).
- **`general`:** `docs/sandbox-verification.md`. This covers the **Since then.** sentence, the §5 row F18 and the §11 **What these rows do not cover.** paragraph (Task 2).

10 run-artifact files excluded from the reviewed diff. Two-pass mode: `harness-runs/task_plan_point_reviews/fix_seatbelt_tests_credential_lstat_task_plan/` does not exist, so Pass 2 had nothing to reconcile.

**Headline conclusions.**

- **The helper mirrors the launcher.** It was read against `cli/templates/scripts/launch-sandboxed-gates.sh` → `lsg_seatbelt_profile_var` (`[ -e "$p" ] || continue`, then `c="$(hr_canonical_path_nogit "$p")" || continue`) and `lsg_deny_write_var` (both `|| continue` sites), and against `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_canonical_path_nogit`. It matches on every outcome:
  - present and resolvable;
  - present but unsearchable (`cd -P` fails, so `resolvedDir` returns `null` and the rule is skipped);
  - refused or absent (`statable` is false, so no rule is written).
- **The change also aligns a fourth case.** For a credential path that is itself a symlink to a file, the old helper's `realpathSync(q)` resolved the leaf. `hr_canonical_path_nogit` keeps the leaf literal, and so does the new helper. A probe checked whether this hides a launcher gap. It ran `bash scripts/scratch-run.sh harness-runs/scratch/branch_review_seatbelt_symlink_leaf.mjs` on this host, and found that a Seatbelt `(deny file-read* (subpath "<link>"))` on the symlink path already refuses `cat <link>` (`Operation not permitted`, status 1). So the launcher's literal-leaf rule holds for a read through the link, and nothing is filed.
- **Case `(sb6)`:**
  - It restores `.ssh`'s mode in a `finally` and skips under uid 0.
  - It asserts both the helper's own prediction and, through `assertProfile`, the launcher's recorded profile.
  - All its imports (`accessSync`, `constants`, `chmod`, `symlink`) are present.
- **Tests were not run by this review.** That is the Run gates phase's job. The in-sandbox half of the task prompt's done-when (`(sb1)`/`(sb5)` passing in a macOS Seatbelt Run gates round) is owed to this branch's own round, as F18's **Confirmation owed:** says.
- **The test-side mirror of the bwrap arm was not changed.** It is task-prompt out of scope, and F18 records the observation.
- **Pass 0 sweep:**
  - `bash /Users/daniel/Work/devscene/scripts/review-sweep.sh --repo /Users/daniel/Work/devscene-fix_seatbelt_tests_credential_lstat` exited 0, with 0 hits and 0 findings. `<MAIN_REPO>` was resolved by the main-checkout fallback (alternates, then the registry's `clone` entry).
  - The new-exported-symbol caller check had nothing to check, because the branch adds no exported symbol.
  - No planning round recorded an `## Incidental findings (not gating)` entry.
  - No task plan carries an `**Assumption:** ` line.
- **Parity:** `phases.parity` is `false`, so no parity check ran.
- **Other layers:** the `plugin`, `docs-retrieval`, `graphscene` and `devscene-flow-host` conventions documents own no changed path.

The two findings below are both wording or record fixes in the F18 row.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Say that `(sb6)` applies no real Seatbelt profile, not that it runs outside any sandbox _(layer: general)_
2. [x] **Finding 1** — Record F18's per-call messages as captured by the reproduction rather than as expected output _(layer: general)_

---

## Must Fix

_None._

---

## Should Fix

### 1. F18 records its per-call messages only as expected output, though the reproduction it records prints them and they can now be quoted as captured
→ [finding_1.md](fix_seatbelt_tests_credential_lstat_code_review/finding_1.md)

### 2. F18 says case `(sb6)` "runs outside any sandbox", but in a Seatbelt Run gates round it runs inside the round's sandbox
→ [finding_2.md](fix_seatbelt_tests_credential_lstat_code_review/finding_2.md)

---

## Nice to Have

_None._

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so this section is empty.

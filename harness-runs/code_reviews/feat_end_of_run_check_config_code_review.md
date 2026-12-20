# Code Review: feat_end_of_run_check_config

## Context

**Branch:** `feat_end_of_run_check_config`
**Date:** 2026-12-20
**Reviewed:** the whole branch diff against `origin/dev`: the `endOfRunChecks` schema, model, shape check and write protection; the narrowed machine-paths check, its new fix and their shared module; the four test suites; this repository's own entry; and the documentation. 17 run-artifact files excluded from the reviewed diff.

The setting is wired end to end: schema, model, shape check, protection, documentation and this repository's configuration agree, and both negative fixtures are asserted. Three defects are left in behaviour. One script layout escapes the write protection, and the fix writes a wrong path in two cases. All three were reproduced with probes in temporary directories. This review ran no test suite; whether the tests pass is for the Run gates phase to establish.

The Pass 0 sweep had 2 hits, both **Machine path** in `docs/development.md`. Both are the fictional `/home/ada` and `/Users/me` examples, so neither became a finding. Every new exported symbol has a caller outside its file. No per-unit review files exist for this branch, so nothing was carried over. The one recorded implementer assumption, on a legal path under a non-string `name`, is implemented as stated.

Every layer the diff touched has a finding.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 5** — Correct the description of gate 6a in the `check-eval-artifacts.sh` header _(layer: general)_
2. [x] **Finding 4** — Stop saying `doctor` checks that an `endOfRunChecks` script exists _(layer: cli)_
3. [x] **Finding 2** — Drop the extra leading slash when the fix rewrites a `//` path _(layer: cli, general)_
4. [x] **Finding 3** — Keep a sibling directory's path intact when its name extends the checkout's _(layer: cli, general)_
5. [x] **Finding 1** — Protect the real file of a script reached through a linked directory _(layer: cli, general)_

---

## Must Fix

### 1. A configured script reached through a linked directory leaves the real file writable
→ [finding_1.md](feat_end_of_run_check_config_code_review/finding_1.md)

### 2. The fix turns a `//`-spelled checkout path into an absolute path
→ [finding_2.md](feat_end_of_run_check_config_code_review/finding_2.md)

### 3. The fix corrupts the path of a sibling directory named after the checkout plus `+`, `@`, `~` or a non-ASCII letter
→ [finding_3.md](feat_end_of_run_check_config_code_review/finding_3.md)

---

## Should Fix

### 4. `check.ts` says `doctor` checks that an `endOfRunChecks` script exists, and it does not
→ [finding_4.md](feat_end_of_run_check_config_code_review/finding_4.md)

### 5. `check-eval-artifacts.sh` still describes gate 6a as it was before this branch
→ [finding_5.md](feat_end_of_run_check_config_code_review/finding_5.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`.

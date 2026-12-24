# Code Review: fix_driver_unpushed_commits

## Context

**Branch:** `fix_driver_unpushed_commits`
**Date:** 2026-12-24
**Reviewed:** the whole branch diff against `origin/dev`, 94 files across the `cli`, `plugin`, `devscene-flow-host` and `general` layers. The branch makes a local run park when its unpushed commits change a workflow file, on all three engines, and keeps the refusal in a GitHub job. 28 run-artifact files excluded from the reviewed diff.

The mechanical sweep ran with no hits. Every new exported name has a caller outside its module. No plan file records an assumption. `tests/test_engine_held_push.py` was run and passes (43 cases); no other suite was run in this review. The four changed scripts under `scripts/` are identical to their templates. The reference-parity phase is off. There were no per-unit review files to reconcile. The planning round's one incidental lead, that the docs fake commit wrapper must take `--hold-workflows`, is settled: `tests/held_push_remote.py` wraps that fake and handles the flag.

One path can still end a run as `failed` after a correct hand push (Finding 1). The other two findings are a duplicated rule and watcher text that this branch made incomplete.

- `plugin`: no finding. Checked clean: direct-instruction prose, the wire literal `/devscene:branch-status` matches against the watcher's text, and the workflow-edit rule in `conventions-writer`.

`.claude/context/conventions.md` → `## Workflow files` still says the run fails in a local run too. That is returned as staleness for a supervised edit and is not a finding.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Correct the watcher's comments and log line about the pairs a park holds _(layer: cli, general)_
2. [x] **Finding 2** — Resolve the push remote in one library function _(layer: cli, general)_
3. [x] **Finding 1** — Check the remote once after an answered held push, whatever the run copy's own ref says _(layer: devscene-flow-host)_

---

## Must Fix

### 1. After a hand push from the run copy, the resumed run never checks the remote, and a later push can fail the run
→ [finding_1.md](fix_driver_unpushed_commits_code_review/finding_1.md)

---

## Should Fix

### 2. `hr_push_held` resolves the push remote with its own copy of `push-branch.sh`'s rule
→ [finding_2.md](fix_driver_unpushed_commits_code_review/finding_2.md)

### 3. The watcher still says a park holds only answered escalations for an uncommitted unit
→ [finding_3.md](fix_driver_unpushed_commits_code_review/finding_3.md)

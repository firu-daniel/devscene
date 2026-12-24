# Test Fix Plan: feat_driver_no_session_handoff — task round 1

## Context

**Branch:** `feat_driver_no_session_handoff`
**Test log:** `harness-runs/test_run_logs/feat_driver_no_session_handoff/task_round_1.log`
**Summary:** The typecheck gate passed; the test gate failed on two legs — gate 4, where one launcher test read the clone before the previous launch's placeholder sweep had finished, and gate 6d, where `docs/watcher.md` spells a plugin command without its prefix.

---

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the fix loop.** `[ ]` markers elsewhere are informational only.

1. [ ] **Finding 1** — Spell the round engine command with its plugin prefix in the watcher guide. _(layer: general)_
2. [ ] **Finding 2** — Wait for the placeholder sweep in the launcher suite's `launchClone`. _(layer: cli)_

---

## Must Fix

### 1. Spell the round engine command with its plugin prefix in the watcher guide
→ [finding_1.md](feat_driver_no_session_handoff_task_round_1/finding_1.md)

### 2. Wait for the placeholder sweep in the launcher suite's `launchClone`
→ [finding_2.md](feat_driver_no_session_handoff_task_round_1/finding_2.md)

---

## Not fixable on this branch

None.

---

## Source failures

No earlier log was named, so each failure is classed as new this round.

- **Gate `test`, leg `4 npm test`** — `not ok 834 - (n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile` → Finding 2. New this round.
- **Gate `test`, leg `6d plugin command spellings carry the prefix`** — `docs/watcher.md:328 — bare command spelling` → Finding 1. New this round.

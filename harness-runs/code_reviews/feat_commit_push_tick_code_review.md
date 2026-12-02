# Code Review: feat_commit_push_tick

## Context

**Branch:** `feat_commit_push_tick`
**Date:** 2026-12-02
**Reviewed:** the whole branch diff against `origin/dev`, 62 files. 27 run-artifact files were excluded from the reviewed diff. The changes reviewed:

- **Wrappers:** `commit-on-branch.sh` gains `--flip`, `ledger_flipped:`, `--require-work`, the front-end exit 4 and the five-value `pushed:`; `push-branch.sh` gains `--hold-workflows` and the shared `hr_send_surface_var`; the new `restore-run-copy.sh` (Tasks 1–3).
- **Planning graph:** reshaped so each flip rides its commit and a `push_branch` node follows each commit node (Task 4).
- **Plugin prose:** the ledger module, the unit loop, the planning fork and the orchestration fork (Tasks 5–7).
- **GraphScene:** static check 13 `atomic-one-predecessor` (Task 8).
- **Flow host:** the commit return block, `push_points`, the drive start, the new function bindings and parks, core-agreement check 14, and the realigned suites (Tasks 9–13).
- **General:** the self-adopted `scripts/` copies, which are byte-identical to their templates, and the docs, fixture and `package.json` wiring (Tasks 14–15).

The task prompt, the story index and the planning round's incidental findings were read for intent.

**Tests.** Every new unit ships its suite: `cli/test/commit-on-branch-flip.test.mjs`, `commit-on-branch-exits.test.mjs`, `push-branch-hold.test.mjs` and `restore-run-copy.test.mjs`; `devscene-flow-host/tests/test_push_points.py`, `test_drive_start.py` and the `drive_scripts.py` support module. The new GraphScene check has one planted case per clause plus its negative fixture, wired into `_NEGATIVES`, `_STATIC_NEGATIVES` and `validate:graphscene-schema`. This review ran no suite, so whether they pass is the Run gates phase's to establish.

**Pass 0.** The sweep (`scripts/review-sweep.sh`) exited 1 with 2 hits, and neither became a finding:

- `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_send_surface_var` sets `set -o pipefail` inside its own command substitution, which leaves the sourcing shell's options unchanged.
- `cli/templates/scripts/restore-run-copy.sh`'s `git -C "$m" add -A` is a `REPRO` line against a throwaway fixture, which the row exempts.

The new-exported-symbol caller check found a caller outside its defining file for every new name, across every layer path.

**Plugin layer.** This check comes from `.claude/context/plugin.md` → `## Verifying a change in this layer`: a wire change is verified by the grep that re-derives its readers. `plugin/` was grepped for every literal this branch adds to or changes in the wrappers' returns and flags: `ledger_flipped:`, the five `pushed:` values, exit 4 (and exit 5), `--flip`, `--require-work`, `--hold-workflows` and `restore-run-copy.sh`. The grep also covered the `commit_sha:` / `plan_flipped:` / `files_committed:` return block those literals sit in.

- **Stale:** one sentence, the "The commit call prints 5 lines" bullet in `plan_orchestration_instructions_core.md` and `user_review_fixes_instructions_core.md`. Neither core is in the diff, and `fe_return` now prints six lines. This is Finding 6.
- **Current:** every other reader is prose this branch rewrote, and each matches the wrapper. These are `autonomous_pause_and_ledger.md` §1.6, the planning fork's `--flip P1` / `P2` / `P3` calls, the orchestration fork's entries 9 and 16 with their `exit 1, 2 or 4` gate, both forks' `pushed:` bullets and `AUTONOMOUS_FLOW.md`'s `restore-run-copy.sh` row.
- **Intentional:** `--require-work` has no flow consumer, which the story index records as deliberate until Phase A's unit-loop commit node.
- **Untouched:** the diff renames no `plugin/` heading, so the anchor sweeps and the `AUTONOMOUS_FLOW` citer sweep have nothing to re-derive.

**Parity.** `phases.parity` is `false`, so no parity cross-check ran.

**Pass 2.** The `per_task_findings_root` (`harness-runs/task_plan_point_reviews/feat_commit_push_tick_task_plan/`) does not exist: per-unit review was off, so nothing was carried over.

**Planning leads.** Of planning round 1's two unacted Should Fix items, the `CALL_FAILURE_PROBLEM` label is still true of the code and is Finding 3. The `flip_p3` planted cases no longer exist, so that lead is stale.

**Left alone.** `.claude/context/graphscene.md` and `.claude/context/devscene-flow-host.md` still enumerate the static checks and core-agreement checks without 13 and 14. Conventions documents are not a plannable target, and the story index records the second as a `stale-rule` entry.

**Open question.** Whether `restore-run-copy.sh` needs a deny-list entry is asked in the return object rather than filed, because it is a decision.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 5** — Commit the self-adopted `scripts/restore-run-copy.sh` with mode `100755` _(layer: general)_
2. [x] **Finding 6** — Correct the commit call's printed line count to 6 in the two orchestration cores _(layer: plugin)_
3. [x] **Finding 4** — Bring the flow-host README's `## Where a planning walk enters` up to the new entry decision _(layer: devscene-flow-host)_
4. [x] **Finding 3** — Observe a held push and a landed-wrong commit under their own problem lines, not as a failed call _(layer: devscene-flow-host)_
5. [ ] **Finding 1** — Raise a function node's escalation by the node, so an answered `branch_gone` is never a writer pair _(layer: devscene-flow-host)_
6. [ ] **Finding 2** — Stage the `--flip` ledger whenever `--flip` resolved a line, so an uncommitted tick lands with the work _(layer: cli, general)_

---

## Must Fix

### 1. A `branch_gone` escalation at a push node is raised by `plan_round`, so its answer restarts the plan writer after `P1` converged
→ [finding_1.md](feat_commit_push_tick_code_review/finding_1.md)

---

## Should Fix

### 2. A ride-on `--flip` whose ledger line is already `[x]` in the tree but not at the tip commits the work without the tick
→ [finding_2.md](feat_commit_push_tick_code_review/finding_2.md)

### 3. A held push and a commit that landed wrong are both observed as "A failed function call parked script-driven planning"
→ [finding_3.md](feat_commit_push_tick_code_review/finding_3.md)

### 4. The flow-host README's `## Where a planning walk enters` still describes the entry decision this branch changed
→ [finding_4.md](feat_commit_push_tick_code_review/finding_4.md)

### 6. Two orchestration cores still say the commit call prints 5 lines, though its front-end return now prints 6
→ [finding_6.md](feat_commit_push_tick_code_review/finding_6.md)

---

## Nice to Have

### 5. The self-adopted `scripts/restore-run-copy.sh` is committed `100644`, while `init` writes it `100755`
→ [finding_5.md](feat_commit_push_tick_code_review/finding_5.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation to diverge from and this section is empty.

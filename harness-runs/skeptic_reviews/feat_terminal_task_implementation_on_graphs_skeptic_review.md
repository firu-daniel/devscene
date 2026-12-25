# Skeptic Review: feat_terminal_task_implementation_on_graphs

## Context

**Branch:** `feat_terminal_task_implementation_on_graphs`
**Date:** 2026-12-25
**Reviewed:** the branch diff against `origin/dev`: the commit wrapper's `--leave-out`, the flow host's typed implementation row and its callers, and the plugin and documentation changes. 36 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (two findings, both fixed on the branch) and the architecture review (none). No parity review exists, because that phase is off.

The new code is wired up: the typed task table holds the implementation row, `run_entry_loop` builds `TerminalLoop` and `GuardedLoopFunctions` only with a terminal drive, and the leave-out list reaches the wrapper. Three cases that arise only because a typed run works in the user's own checkout break a requirement of the task prompt or a rule of the lessons ledger. Each was reproduced by a probe, and each fix was patched in at run time and shown to work on the cases its finding adds.

One probe call started the whole `devscene-flow-host` suite by mistake, with the first draft of the fixes patched in. It was moved to the background with only its first progress lines seen, and nothing here rests on it. So no suite run confirms that the fixes leave the other tests passing.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Screen an edited task prompt before the hand-off to the reviews _(layer: devscene-flow-host)_
2. [x] **Finding 2** — Keep nested repositories and submodules from counting as a task's work _(layer: devscene-flow-host)_
3. [ ] **Finding 1** — Ask about a user's ignored file that a task's ignore change uncovers _(layer: devscene-flow-host, general)_

---

## Must Fix

### 1. A user's git-ignored file is committed and pushed, or removed, when a task changes an ignore rule
→ [finding_1.md](feat_terminal_task_implementation_on_graphs_skeptic_review/finding_1.md)

### 2. A nested repository or a moved submodule in the user's checkout counts as a task's work, so a task that changed nothing is ticked
→ [finding_2.md](feat_terminal_task_implementation_on_graphs_skeptic_review/finding_2.md)

### 3. A task prompt edited while the last implementer is out reaches the reviews unscreened
→ [finding_3.md](feat_terminal_task_implementation_on_graphs_skeptic_review/finding_3.md)

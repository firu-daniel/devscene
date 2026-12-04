# Skeptic Review: feat_setup_ledger

## Context

**Branch:** `feat_setup_ledger`
**Date:** 2026-12-04
**Reviewed:** the whole branch diff against `origin/dev`: 32 files, +1561/−374. That covers `host/ledger_creation.py`, the `write_ledger` / `commit_ledger` / `mark_screened` functions, the four new nodes in `task_setup.graph.json`, the gate's move ahead of the setup row in `host/engine_run.py`, `--remote-skipped` in `commands/run_driver.py`, the watcher's driver-first launch, the plugin contracts and the developer documents. 23 run-artifact files were excluded from the reviewed diff.

**De-duplicated against:** `harness-runs/code_reviews/feat_setup_ledger_code_review.md` and its three findings: the stale README / `phases.py` order sentence, the stale graph `description`, and the stub's pre-removal `Source:` / `- skipped:` lines. `phases.parity` is `false`, so no parity review exists. No `architecture_branch_reviews` index exists for this branch. The planning rounds' folders carry no `## Incidental findings (not gating)` section. Nothing below repeats a finding those reviews raised.

**Adversarial checks run.**
- **Check 1 (wiring).** `create_ledger`, `mark_screened_entry`, `REMOTE_SKIPPABLE`, `SEEDED_BY_*`, `write_ledger`, `commit_ledger` and `mark_screened` all have callers. Each function node is bound in the shipped graph. The watcher passes `--remote-skipped qa` through `job_qa_remote_skipped task`.
- **Check 2 (runtime-address leg).** `write_ledger` and the gate both hash `request.graph_files`, which is `table_graph_files(flows, setup + table)` in `commands/run_driver.py` → `_drive`, through the same `read_graph_hash`, so a fresh drive's digests agree. The `--artifact ledger` subject resolves in `ucl_artifact`. The parity leg is inert.
- **Check 3 (citations).** I opened the task prompt's `## Decided` items that the story plan cites (**Function nodes**, **Ledger first**, the graph-hash digest) and its leads. Each says what the plan claims.
- **Check 4 (divergences).** The divergences the plan kept are the gate's "no line recorded" path, the `## Run mode` heading and the engine session's own screen. Each rests on a lead worded "possibly", and none breaks a sibling precedent.

**Headline conclusion.** One net-new Must Fix (check 5, a stuck state). The branch adds a committed ledger state the engine-session path cannot leave: `P0` `[ ]`, written by the driver before its screen finishes. If the run is later driven by the engine session alone, nothing flips `P0`. The watcher's ledger readers then report planning `pending` forever, and a finished run is classified `paused` / `unfinished` instead of `completed`.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Have the engine session's planner flip a driver-written `P0` `[ ]` to `[x]` once its screen passes _(layer: plugin)_

---

## Must Fix

### 1. A ledger the driver wrote with `P0` `[ ]` is never closed on the engine-session path, so the finished run can never be classified `completed`
→ [finding_1.md](feat_setup_ledger_skeptic_review/finding_1.md)

---

## Should Fix

_None._

---

## Nice to Have

_None._

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so this section is empty.

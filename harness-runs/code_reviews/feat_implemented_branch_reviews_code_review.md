# Code Review: feat_implemented_branch_reviews

## Context

**Branch:** `feat_implemented_branch_reviews`
**Date:** 2026-12-07
**Reviewed:** the whole branch diff against `origin/dev`, 48 files, +3190 / −296, in five segments:

- `cli`: the two shipped review graphs and their `OUTER_LOOP_SCRIPTS` rows, the watcher's readiness for pending review entries, the `scriptDrivenPlanning` doc comment, and their tests.
- `plugin`: the driver-path notes in `plan_orchestration_instructions_core.md` `## Phase A1.5` / `## Phase A2`, the heartbeats moved inline so each heading carries one fenced block, and `AUTONOMOUS_FLOW.md`.
- `devscene-flow-host` source:
  - `defaultBranch` read into `HarnessConfig`;
  - `PARITY_REVIEW_ENTRIES` / `ARCHITECTURE_REVIEW_ENTRIES`, the review entries `flip_ledger_entry` now accepts, and `commit_review_file`;
  - the flow-qualified park origin `origin_node`;
  - `ReviewGenerator` with `open_unit`'s absent-index rule, `commit_review` and `flip_review_entry`;
  - the reviewer prompt cut from the core;
  - `decide_loop_entry`'s generator branch, the generator-aware loop exits, `PARITY_ROW` / `ARCHITECTURE_ROW` and the two `PHASE_TABLES` rows.
- `devscene-flow-host` tests and README: the generator variant of the canonical graph, core-agreement checks 16 and 17, and the end-to-end `run_engine` cases.
- `general`: `docs/flow-graph-walker.md`, `docs/watcher.md`, `docs/config.md`, `docs/development.md`, `package.json` → `validate:graphscene-schema`, and the schema description.

30 run-artifact files excluded from the reviewed diff.

**Tests.** Every accompanying test the touched layers' conventions documents require is present. Each new function node owes two edges, and both are in the graphs and held by `devscene-flow-host/tests/core_agreement.py`:

- an `error` edge to `<ask>` resuming at itself (check 12);
- for `commit_review` and `flip_review_entry`, a `landed_wrong` edge too (check 14).

Each new graph also has:

- its `CORE_FOR_FLOW` row, `_FUNCTION_TABLES` entry and load in `test_core_agreement.py`;
- its `OUTER_LOOP_SCRIPTS` row, with an idempotent landing asserted in `cli/test/outer-loop-scripts.test.mjs` → `WALKER_FILES`;
- its `validate:graphscene-schema` listing.

The branch adds no new test file, so no tree guard registration is owed. This review runs no suite; whether the suites pass is the Run gates phase's to establish.

**Pass 0.** `bash <MAIN_REPO>/scripts/review-sweep.sh --repo <repo_root>` exited `0`: no hits, so no finding comes from it. The new-exported-symbol caller check covered every new module-level public name under `devscene-flow-host/src` and `cli/src`, and every one has a caller outside its defining file:

`origin_node`, `REVIEW_PLAN_FILE_UNIT`, `GENERATE_NODE`, `COMMIT_REVIEW`, `FLIP_REVIEW_ENTRY`, `ReviewGenerator`, `open_unit`, `LOOP_PASSED_LINE`, `LOOP_GENERATE_NEXT_STEP`, `LOOP_GENERATE_BUDGET_NEXT_STEP`, `DEFAULT_BRANCH_TOKEN`, `PARITY_REVIEW_FLOW`, `ARCHITECTURE_REVIEW_FLOW`, `PARITY_ROW`, `ARCHITECTURE_ROW`, `PARITY_REVIEW_PHASE`, `ARCHITECTURE_REVIEW_PHASE`, `PARITY_REVIEW_ENTRIES`, `ARCHITECTURE_REVIEW_ENTRIES`.

**Plugin layer.** The `plugin` segment was checked against `.claude/context/plugin.md` and is clean:

- **Placeholder vocabulary and cores are literal-free** (`## The placeholder vocabulary`; `## Cores, forks and the single-owner rule` rule 4). The two new script-driven-path paragraphs under `### A1.5.3 Fix loop` and `### A2.3 Fix loop` use only tokens the core declares — `<commit_call>`, `<scripts_dir>`, `<parity_review_path>`, `<arch_review_path>` — and carry no adopter literal, slash-command name or absolute path. The `--flip` they name is a flag `commit-on-branch.sh` documents, and rows `A1.5.3` / `A2.3` exist in `unit_loop_core.md` → `## The unit loop`.
- **Cited headings are wires** (`## Citation`). No heading in `plan_orchestration_instructions_core.md` or `plugin/docs/AUTONOMOUS_FLOW.md` was renamed, and the routing row's new citations `## Phase A1.5 — Business-parity review of the implemented branch` and `## Phase A2 — Architecture review of the implemented branch` resolve.
- **Narration surfaces are prescribed** (`## Wires: dispatch in, return out`). The A1.5.1 and A2.1 heartbeats moved inline unchanged; their literals `[A1.5 · parity-review · iter 0] → business-parity-reviewer` and `[A2 · arch-review · iter 0] → architecture-reviewer` are byte-identical to the strings `devscene-flow-host/tests/test_loop_prompts.py` and `test_engine_run.py` quote.

**Parity.** `phases.parity` is `false` in this repository, so no reference-implementation cross-check applies.

**Inputs that produced nothing.** The planning rounds' one incidental lead was `architecture_reviews/…/review_2.md`, about Task 17's `**Depends on:**` list. It is a plan-structure note with no counterpart in the diff. The task plans record no `**Assumption:** ` line. Pass 2 was a no-op: the supplied `per_task_findings_root`, `harness-runs/task_plan_point_reviews/feat_implemented_branch_reviews_task_plan/`, does not exist, so per-unit review was off.

**What the review found.** The two routes, the resume decisions and the hand-off were walked against the code:

- **Clean pass:** two `ledger-flip` commits.
- **`FAIL`:** an index commit carrying `*g`, the fix loop, then `*f`.
- **Resumes:**
  - `*g` `[x]` with no index goes straight to `close`;
  - `*g` `[-]` with `*f` `[-]` is `LoopDone`;
  - a `[-]` / open mismatch is a `RecordError`;
  - a park in one loop graph is never read as standing in another, through `origin_node`.
- **Hand-off:** at `Bg`.

All of these hold. Three findings remain:

- one broken documentation pointer;
- a new watcher mirror with no check holding it to its source;
- an asymmetry in how a reviewer's contract breach recovers, which leaves a park the next drive refuses again (`harness-runs/lessons.md` → `## Unattended control loops`).

---

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the per-item fix loop.** The orchestrator walks the `[ ]` entries below top to bottom. The committing role flips each one to `[x]` as that fix's commit lands. Each entry resolves 1:1 to `harness-runs/code_reviews/feat_implemented_branch_reviews_code_review/finding_<K>.md`.

1. [x] **Finding 1** — Cite the renamed watcher test by its current name in `docs/watcher.md` _(layer: general)_
2. [x] **Finding 2** — Hold `PLANNING_DRIVER_REVIEW_ENTRIES` to the flow host's review-entry constants and name their owner _(layer: cli, general)_
3. [x] **Finding 3** — Fail a reviewer `PASS` that left the index on disk at `generate`, so its answer re-dispatches the reviewer _(layer: devscene-flow-host)_

---

## Must Fix

### 3. A reviewer `PASS` that leaves the index on disk parks at `pass_flip`, and the answer re-runs a flip that refuses again instead of re-dispatching the reviewer
→ [finding_3.md](feat_implemented_branch_reviews_code_review/finding_3.md)

### 1. `docs/watcher.md` still cites the watcher test by the name Task 2 renamed it from
→ [finding_1.md](feat_implemented_branch_reviews_code_review/finding_1.md)

---

## Should Fix

### 2. The watcher's new `PLANNING_DRIVER_REVIEW_ENTRIES` mirror has no check holding it to the flow host, and names the wrong owner
→ [finding_2.md](feat_implemented_branch_reviews_code_review/finding_2.md)

---

## Nice to Have

_None._

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false` in `devscene.config.json`, so there is no reference implementation to diverge from and this section has no call-outs.

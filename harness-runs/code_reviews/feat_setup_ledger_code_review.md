# Code Review: feat_setup_ledger

## Context

**Branch:** `feat_setup_ledger`
**Date:** 2026-12-04
**Reviewed:** the whole branch diff against `origin/dev`: 31 files, +1557/−369. It covers:

- the new `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py` (Task 1);
- `mark_screened` in `host/screen_record.py` and `host/screen_functions.py` (Task 2);
- `write_ledger` and `commit_ledger` in `host/setup_functions.py` (Task 3);
- the four new nodes in `cli/templates/scripts/flows/task_setup.graph.json` (Task 4);
- the gate's new place in `host/engine_run.py` and the drive plumbing through `host/setup_run.py` (Task 5);
- `--remote-skipped` in `commands/run_driver.py` (Task 6);
- the watcher's driver-first launch in `cli/templates/scripts/autonomous-watcher.sh` (Task 7);
- the plugin contracts, with step 4a retired (Task 8);
- the developer documents and the self-adopted copies under `scripts/` (Task 9);
- the tests that ship with all of the above.

18 run-artifact files were excluded from the reviewed diff.

**Headline conclusions.**

- **Tests.** Every unit the conventions documents require a test for has one, and the new test files open with their rule. `test_ledger_creation.py` holds `LEDGER_TEMPLATES["task"]` byte-equal to the §1.3 task-engine fenced block. That is a one-fixed-file read, so no tree-guard entry is owed. `test_engine_run.py` covers a fresh drive (ledger written once, gate `unchanged`, no `graph-hash` commit), a graph change on a resume parking before the setup row, and a no-line resume. `cli/test/watcher-planning-driver.test.mjs` asserts `--remote-skipped qa` in job mode and its absence locally. This review ran no suite: whether the tests pass is the Run gates phase's to establish.
- **Function nodes.** Every new node routes `error` to `<ask>` resuming at itself. `commit_ledger` and `commit_marked` carry `landed_wrong`, and `core_agreement.py` gains the `COMMIT_LEDGER` edge.
- **Shared names.** The ledger's graph-hash digest is computed over the very `graph_files` the gate hashes.
- **Self-adopted copies.** `scripts/autonomous-watcher.sh` and `scripts/flows/task_setup.graph.json` are byte-identical to their `cli/templates/scripts/` sources.
- **Plugin contracts.** The three `plugin` hunks pass `.claude/context/plugin.md` with no finding. They are in `plugin/commands/branch-start-plan-autonomous.md` (step `4a.` and its `## Context` mention), `plugin/instructions/autonomous_pause_and_ledger.md` (the graph-hash paragraph under `### 1.3 Templates`, the new script-driven paragraph in `### 1.4 Creation`, the screen-parks bullet, and the `P0` writer sentence in `### 1.5 Who flips`) and `plugin/instructions/prompt_injection_screen.md` (the "Under script-driven planning" paragraph). The checks:
  - **Readers of the retired wires.** `## Verifying a change in this layer` requires a grep that re-derives the readers of a changed wire. I ran `git grep -n -e 'SCRIPT-DRIVEN ON THIS LAUNCH' -e 'step 4a'` over the tree, excluding `harness-runs/`. It finds only three places. `cli/test/watcher-planning-driver.test.mjs` asserts that the clause is absent. `docs/flow-graph-walker.md` holds the **Changed** record of this retirement. The dated notes under `docs/run-phases-graph-research/` record history. No live reader is left pointing at a retired wire.
  - **Cited headings.** `## Writing agent prose` and `## Citation` require cited headings to stay byte-identical. `### 1.3 Templates (fixed — the driving fork lays this down verbatim, substituting `<branch>`)` and `### 1.4 Creation` are unchanged. Their citers still resolve, including `prompt_injection_screen.md`, `devscene-flow-host/tests/core_agreement.py` → `_TEMPLATES_HEADING`, and the header comments in the lib, the host modules and the tests.
  - **Adopter values.** The new prose spells no adopter value as a literal. Paths appear as `<scripts_dir>`, `<branch>` and `<MAIN_REPO>` placeholders or as this repository's own source anchors, as the text around them already did.
  - **Commit subjects.** `## The commit-message policy` requires every quoted subject to come from `ucl_artifact`. The quoted subject `chore: Flow progress <entry-id> for <branch>`, and its `P0` instance, is the `ledger-flip` subject in `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`. The `--artifact ledger` and `--artifact graph-hash` kinds the prose names are both in that set.
- **Pass 0 sweep.** `review-sweep.sh` exited `0`: no hits, so no findings from it.
- **Caller check (half b).** Every new non-command export has a caller outside its defining module: `create_ledger` in `host/setup_functions.py`, `mark_screened_entry` in `host/screen_functions.py`, `REMOTE_SKIPPABLE` in `commands/run_driver.py`. No dead feature.
- **Incidental findings.** The planning rounds' review folders carry no `## Incidental findings (not gating)` section. The three parity and user-review folders do not exist.
- **Per-unit review (Pass 2).** The `per_task_findings_root` folder does not exist (per-unit review was off), so Pass 2 was a no-op.
- **Parity.** `phases.parity` is `false`, so no parity cross-check applies.

What remains is three findings, each a stale description or test-fidelity item. None is a Must Fix.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Drop the pre-removal `Source:` and `- skipped:` lines from the watcher suite's `uv` stub ledger _(layer: cli)_
2. [ ] **Finding 1** — Restate the setup rows' order against the gate in the flow host's README and `host/phases.py` _(layer: devscene-flow-host)_
3. [ ] **Finding 2** — Correct `task_setup.graph.json`'s "before the ledger is read" description in both copies _(layer: cli, general)_

---

## Must Fix

_None._

---

## Should Fix

### 1. The flow host's README and `host/phases.py` still say the setup rows run before the ledger is read and before the gate
→ [finding_1.md](feat_setup_ledger_code_review/finding_1.md)

### 2. `task_setup.graph.json`'s description still says the driver walks it "before the ledger is read"
→ [finding_2.md](feat_setup_ledger_code_review/finding_2.md)

---

## Nice to Have

### 3. The watcher suite's `uv` stub stands in for the driver's ledger write but still writes the pre-removal `Source:` and `- skipped:` lines
→ [finding_3.md](feat_setup_ledger_code_review/finding_3.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so this section is empty.

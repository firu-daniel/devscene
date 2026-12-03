# Skeptic Review: feat_setup_screen

## Context

**Branch:** `feat_setup_screen`
**Date:** 2026-12-03
**Reviewed:** the whole branch diff against `origin/dev`: 37 files, 3091 insertions and 148 deletions. 27 run-artifact files were excluded from the reviewed diff. The review covers:

- the `task_setup` graph and its self-adopted copy;
- the screen script's header;
- the plugin's screen and ledger instructions;
- the new flow-host modules `host/screen_calls.py`, `host/screen_functions.py`, `host/screen_dispatch.py`, `host/screen_record.py` and `records/worktree_status.py`;
- the dispatching `run_setup` and its `engine_run` plumbing;
- `commit_artifact`'s `--path`;
- `reply_text`;
- `docs/flow-graph-walker.md` and `docs/watcher.md`;
- the tests that ship with all of these.

**De-duplicated against:** `harness-runs/code_reviews/feat_setup_screen_code_review.md` and its four findings. No parity review exists (`phases.parity` is `false`), and no architecture branch review exists for this branch. Nothing below repeats a finding those reviews filed. The architecture round's one incidental lead (the real-graph suites staying red until Task 8) was checked and is stale.

**What was checked.**

- **Check 1 (wiring).** Every screen function, the prompt builder, the reply sink, the halt writer and `--path` are reached from `run_setup` / `run_engine`.
- **Check 2 (runtime address).** The verdict file path composes to `<stateDir>/scratch/prompt-injection-screen-<branch_fold>/verdict.md`, with the same fold as the plugin's step 3, and the script accepts it under `<stateDir>/scratch/`.
- **Parser against the script.** The `plan`, `park` and `verdict` parsers agree with the script's PLAN, PARK and VERDICT header grammar.
- **Check 3 (justifications).** Every cited justification was opened. One does not hold: the test suite's claim that the setup session creates the dispatch counter.

**Headline.** That false premise hides a real crash, Finding 1. The setup row's reviewer dispatch raises `RecordError` on a run copy that has no `.dispatch_counter`, which is the state of every new run copy until its first planning drive. The driver then exits `2`. Finding 2 corrects a docstring, added by the code-review fix loop, that states a dispatch cap which does not exist.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Correct `ScreenFunctions`' docstring: a docs-engine cycle has no dispatch cap and never ends _(layer: devscene-flow-host)_
2. [ ] **Finding 1** — Create the dispatch counter in `run_setup` when absent, and drop the test suite's false premise that the setup session creates it _(layer: devscene-flow-host)_

---

## Must Fix

### 1. The setup row's reviewer dispatch crashes the driver on a run copy that has no `.dispatch_counter`, and the test suite plants one on a false premise
→ [finding_1.md](feat_setup_screen_skeptic_review/finding_1.md)

---

## Should Fix

### 2. `ScreenFunctions`' docstring says a docs-engine cycle "ends only at the dispatch cap", but the setup drive sets no dispatch cap
→ [finding_2.md](feat_setup_screen_skeptic_review/finding_2.md)

---

## Nice to Have

None.

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`, so there is no reference implementation to diverge from.

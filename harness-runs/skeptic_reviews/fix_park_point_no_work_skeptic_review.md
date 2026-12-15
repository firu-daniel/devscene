# Skeptic Review: fix_park_point_no_work

## Context

**Branch:** `fix_park_point_no_work`. **Date:** 2026-12-15. **Reviewed:** the whole branch diff against `origin/dev`, adversarially, covering 25 changed files in four segments: the six shipped unit-loop graphs (`cli`), the `layer-implementer` contract, its return schema and the three unit-loop instruction cores (`plugin`), `host/loop_prompts.py`, `host/entry_loop.py`, the README and the suite (`devscene-flow-host`), and the self-adopted `scripts/flows/` copies plus `docs/flow-graph-walker.md` (`general`). 20 run-artifact files excluded from the reviewed diff. **De-duplicated against:** `harness-runs/code_reviews/fix_park_point_no_work_code_review.md` and its Findings 1–3, all ticked and fixed on the branch (`4b99a554`, `606b3c29`, `c4650104`), and `harness-runs/architecture_branch_reviews/fix_park_point_no_work_arch_review.md`, which has no findings. There is no parity review, because `phases.parity` is `false`. No task plan records an `**Assumption:** ` line. The incidental-findings grep found no lead: of the five planning-round folders, the two that exist have no such section, and the other three do not exist.

**What was checked.**

- **Check 1 (wiring).** The new outcome reaches every place it has to:
  - All six graphs that dispatch `layer-implementer` were found by grepping every graph under `cli/templates/scripts/flows/` and the host for `layer-implementer`: architecture review, branch review, implementation, parity review, Run gates and skeptic review. Each one declares `park_point_landed` in `vocabulary.outcomes` and routes it on `implement` to `advance` with `reset: iteration`.
  - Both `EntryLoopExecutor` construction sites, `host/loop_run.py` and `host/fix_loop.py`, share the one `run` path. On that path only `IMPLEMENTED_OUTCOME` calls `UnitNotes.report_implemented`, so a unit every layer of which closed `park_point_landed` keeps `_without_work` set after `begin_unit`. `EntryLoopFunctions._commit` then passes `require_work=False`.
  - `host/commit_points.py` is the only code that passes `--require-work`. No plugin prose or template script computes it.
  - No code outside `loop_prompts.py` lists outcomes by literal: a `git grep` for `"prohibited"` and `already_passing` outside Markdown and the graphs found no other list.
- **Check 3 (citations).** Every cited anchor resolves, and each says what the change claims:
  - `unit_loop_core.md` → `#### The park-point close`, `**The commit's record.**` and step 3's new bullet.
  - The `docs/flow-graph-walker.md` decision bullet cites `tests/entry_loop_graph.py`, `host/loop_prompts.py` and `host/entry_loop.py` → `UnitNotes.require_work`.
  - The park-point close says the body line is `mark <unit token> done — <set>`. `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_body_record` writes exactly that when there is no disposition cause, no already-passing cause, a work count of 0 and a non-empty index-only set.
- **Check 4 (divergences).** No divergence is marked intentional on this branch. The task prompt's suggested names (`waiting_answer`, `waiting_user_owed`) were replaced with a reason, which the story's `## Context` records.
- **Check 5 (runtime).** The `feat_commit_push_tick` guarantee holds:
  - A drive entered past `pick` starts with a fresh `UnitNotes`, so `require_work` is true.
  - A `no_work` redo returns to `pick`, whose `begin_unit` resets both the flag and `generation`.
  - In a mixed unit, one layer returning `implemented` brings the requirement back.
  - The park-point clause memory, keyed on `(word, id, generation)`, survives the clause swap that happens when a disposition replaces an earlier already-passing clause, because `drain`/`add` re-adds every other clause.
  - An answered park on the unit is consumed by that unit's `commit_entry`.
  - An index-only park-point commit is later listed by `host/closing_observations.py` → `_index_only` as "A unit's commit changed only its index". That is a pre-existing report on every index-only commit and is not a defect.

**Headline:** no net-new findings.

## Phase 2 Readiness — Ordered Fix List

No findings.

# Skeptic Review: fix_graphscene_neutral_route_label_name

## Context

**Branch:** `fix_graphscene_neutral_route_label_name`
**Date:** 2026-12-31
**Reviewed:** the whole-branch diff against `origin/dev`, 138 files: `graphscene/`, the shipped graphs and `flow-walker.sh` under `cli/templates/scripts/`, `devscene-flow-host/`, their self-adopted copies under `scripts/`, and the root documentation. 22 run-artifact files excluded from the reviewed diff.

The findings are de-duplicated against `harness-runs/code_reviews/fix_graphscene_neutral_route_label_name_code_review.md` (two findings, both fixed) and `harness-runs/architecture_branch_reviews/fix_graphscene_neutral_route_label_name_arch_review.md` (one finding, fixed). No business-parity review exists, because `phases.parity` is `false`. The task plans hold no `**Assumption:** ` line, and the planning rounds hold no incidental findings.

Checks run, all clean:

- **Check 1, reachability.** `RouteEdge.milestone` is built in `adapters/builder.py`, read by `engine/transitions.py` → `follow_edge`, saved and read back by `adapters/walk_json.py`, and used by the host in `host/planning_entry.py`, `host/printed_reads.py` and `commands/render.py`. A repository-wide search finds no reader of the old edge key, the old passage type or the old passage kind, and no leftover alias.
- **Check 2, runtime address.** The branch composes no address. The parity leg did not run.
- **Check 3, justifications.** The two version raises rest on rules that exist and say so: the schema's `formatVersion` description and the `walk_json.py` docstring. Each item of the task prompt's `## Done when` holds in the code:
  - The name `ledger` appears nowhere under `graphscene/`.
  - A graph with the old key is refused at the schema stage, by the planted case in `devscene-flow-host/tests/test_walking.py`.
  - The shipped graphs differ from `origin/dev` only in `formatVersion`, `description` and the three renamed keys (`P1` once, `P2` twice), so every route is unchanged. The copies under `scripts/` are identical to their templates.
  - `render.py` still prints `ledger: <id>`, and the branch edits no expected `ledger` line in the `cli` walker suites.
  - A walk saved at the call after the plan review passed is read back from disk and continued, by the case in `devscene-flow-host/tests/test_planning_entry.py`.
- **Check 4, divergences.** Nothing is marked as an intentional divergence.
- **Check 5, runtime behaviour.** A walk saved before this branch is refused by its version. `decide_planning_entry` treats it as no saved walk and starts from the ledger, giving the reason. The host's printed-reads record keeps its `["ledger", <entry>]` form, so a record written before the branch still reads.

Run in this review: `test_planning_entry.py`, `test_walking.py`, `test_printed_reads.py` and `test_render.py` of `devscene-flow-host`, 137 tests, all passing. The `cli` and `graphscene` suites were not run here; what is said of them above was read, not executed.

`.claude/context/graphscene.md` still states format 6 and walk-state version 3. That is reported as corpus staleness, not as a finding.

No net-new findings.

## Phase 2 Readiness — Ordered Fix List

No findings.

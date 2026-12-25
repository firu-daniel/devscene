# Code Review: feat_terminal_docs_run_on_graphs

## Context

**Branch:** `feat_terminal_docs_run_on_graphs`
**Date:** 2026-12-25
**Reviewed:** the branch diff against `origin/dev`: the terminal drive, its record, the user-change guard and the `run` / `returned` verbs in `devscene-flow-host/`; the script hand-off, graphs and READMEs in `cli/`; the cut docs flow and the two new instruction modules in `plugin/`; the run-report docstrings; and the documentation. The production code, the instruction files and the documentation changes were read. Of the new test files, `test_users_changes.py` was read in large part, and the others were checked for their header and case names only. 38 run-artifact files excluded from the reviewed diff.

The engine refactor keeps the headless order of steps: `end_drive` and `_run_docs_rows` take the same steps as the code they replace, and every terminal-only behaviour sits behind `terminal` or `users_checkout`. This was judged by reading; no test suite was run, because the Run gates phase runs them. Two probes were run. They showed that a user's edit made while no agent is out is lost or taken over without a question (Finding 1), and that a finished checklist still asks about a register (Finding 3).

The review sweep gave one hit, `devscene-flow-host/tests/test_arguments.py` for "Requirement-name normalisation retyped", and it became no finding: the line turns a flag name into a keyword, not a requirement into a dependency name. The new exported symbols that were checked have callers. No per-unit review folder exists for this branch, so nothing was carried over. `phases.parity` is `false`.

- `cli`: no finding. The hand-off takes the main checkout from the script's own place, both copies of `flow-walker.sh` are identical, and the hand-off suite covers the new verbs and refusals.
- `devscene-run-report`: no finding. The change is to docstrings only, and they name the writer of each line form.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Show the user the whole question file on `action: ask` _(layer: plugin)_
2. [x] **Finding 4** — Correct the README sentence on which document is not put back _(layer: devscene-flow-host)_
3. [x] **Finding 3** — Leave the registers out of the user-change check once no entry is open _(layer: devscene-flow-host)_
4. [ ] **Finding 1** — Tell the user's edit of a document from the run's by whether an agent was out _(layer: devscene-flow-host, general)_

---

## Must Fix

### 1. A document the user edits while no agent is out is deleted, reverted or rewritten without a question
→ [finding_1.md](feat_terminal_docs_run_on_graphs_code_review/finding_1.md)

### 2. On `action: ask` the session shows only the `## Q<k>` sections, which leave out what the user has to act on
→ [finding_2.md](feat_terminal_docs_run_on_graphs_code_review/finding_2.md)

---

## Should Fix

### 3. With every box ticked, the run still parks over an edited `needs_review.md` or `parity_gaps.md` it will not touch
→ [finding_3.md](feat_terminal_docs_run_on_graphs_code_review/finding_3.md)

### 4. The flow host's README says a failed writer's document is not put back, but it is
→ [finding_4.md](feat_terminal_docs_run_on_graphs_code_review/finding_4.md)

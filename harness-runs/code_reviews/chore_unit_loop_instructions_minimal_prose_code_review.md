# Code Review: chore_unit_loop_instructions_minimal_prose

## Context

**Branch:** `chore_unit_loop_instructions_minimal_prose`
**Date:** 2026-12-18
**Reviewed:** the whole branch diff against `origin/dev`: the nine unit-loop and run-state instruction files, the copies of their shared blocks in other plugin files, the new `docs/instruction-files.md`, the re-pointed tests and tree guards, and the developer documents that cite the moved notes. 35 run-artifact files excluded from the reviewed diff.

No Must Fix. The old and new text of each instruction file was compared rule by rule, and no route, edge case, command, exit code or wire string was found missing. The five findings are leftovers: two headings with nothing under them, one sentence that names the old place of a moved list, comments that quote or point at text this branch changed, and one lost code span. The deterministic sweep exited 0 with no hits. The diff adds no exported symbol under a layer path, so there was no caller to check. The per-unit findings root is empty, so nothing was carried over. Run during this review, all passing: the twelve `cli` suites registered as tree guards over the changed plugin prose or `docs/instruction-files.md`, the flow host's `test_ledger_creation.py`, `test_run_gates_agreement.py` and `test_core_agreement.py`, and `scripts/check-typos.sh`. The full suite and the type check were not run; they belong to the Run gates phase. A read-only probe compared every quoted phrase, bold label and heading in the repository's documents, tests and scripts with the old and new plugin text; its one unexplained hit is Finding 3. Every tree guard whose roster moved has an entry for `docs/instruction-files.md` in `devscene.config.json`. `.claude/review-sweep.md` still exempts a sentence that left `plugin/instructions/mode_contract.md`; the plan leaves that to the next `/devscene:analyze sweep`.

Every layer the diff touched (`cli`, `plugin`, `general`) has a finding below.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Stop quoting the reworded overload sentence in a walker test comment _(layer: cli)_
2. [x] **Finding 4** — Name the roster's new home in two recorded-failure comments _(layer: cli)_
3. [x] **Finding 5** — Restore the code span around the directory command in the digest's write step _(layer: plugin)_
4. [x] **Finding 1** — Point the sandbox record's note at the list that now quotes its heading _(layer: general)_
5. [ ] **Finding 2** — Delete two citer headings left with nothing under them _(layer: plugin)_

## Should Fix

### 1. The sandbox record names the wrong file as the one quoting its heading
→ [finding_1.md](chore_unit_loop_instructions_minimal_prose_code_review/finding_1.md)

### 2. Two shared modules keep an empty `## Who may cite this` heading
→ [finding_2.md](chore_unit_loop_instructions_minimal_prose_code_review/finding_2.md)

### 3. A walker test comment quotes a ledger sentence this branch reworded
→ [finding_3.md](chore_unit_loop_instructions_minimal_prose_code_review/finding_3.md)

## Nice to Have

### 4. Two recorded-failure comments name the roster's old heading
→ [finding_4.md](chore_unit_loop_instructions_minimal_prose_code_review/finding_4.md)

### 5. The digest's write step lost the code span around its directory command
→ [finding_5.md](chore_unit_loop_instructions_minimal_prose_code_review/finding_5.md)

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`.

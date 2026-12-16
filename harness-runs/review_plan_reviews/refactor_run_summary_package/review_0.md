# Review plan meta-review — iteration 0

## Nice to Have
1. **The index has no intentional-divergence call-out section.** Refers to "Structure", in `harness-runs/code_reviews/refactor_run_summary_package_code_review.md`.
   The index ends after `## Should Fix`. The format fixture (`sample_code_review.md`) places `## Out of scope / verified-OK (intentional divergences / call-outs)` after the severity sections and says it stays empty when `phases.parity` is `false`, as it is here. No parser keys off this heading, and the fix loop reads only the readiness list and `finding_1.md`, so nothing breaks. The only effect is that the index differs from the fixture's shape.
   **Fix:** in the index, either add the empty call-out heading after `## Should Fix` with one line saying that parity is off, or leave the index as it is. No other file changes.

Checked and found sound, not a finding:

- **Correspondence.** The readiness list has one entry, `1. [ ] **Finding 1**`, and `## Should Fix` has one pointer. Both resolve to `refactor_run_summary_package_code_review/finding_1.md`, which is the only file in the folder. Neither the index nor the folder has a round suffix, so their names match.
- **Finding 1 is correct and graded correctly.** All four quoted docstring strings are in the files the finding names: `commands/run_summary.py` line 3, `render/run_summary.py` line 17, and `tests/test_run_summary.py` lines 1 and 11. `devscene-run-report` contains no `commands/flow_walker.py`, `records/atomic_file.py`, `host/` layer or `tests/test_machine_paths.py`. The finding is about doc comments only. `finding_grades.md` → `## Never a Must Fix on its own` rules those out as a Must Fix, so Should Fix is the right grade. Every replacement line stays within 100 characters. The test-run paragraph runs only the test file the fix edits and leaves the tree guards to point 7, as `unit_loop_core.md` → `## The test-run rule` points 3, 4 and 7 allow.
- **Missed checks.** The diff touches `cli`, `devscene-flow-host` and `general` (the new `devscene-run-report/` files fall to the catch-all layer, which has no `layers` entry of its own). `cli` and `devscene-flow-host` each have a clean-pass rationale. `general` has Finding 1, drawn from `.claude/context/conventions.md` → `## The testing bar`. Every item `conventions.md` → `## What accompanies a new unit of each kind` requires for **A Python package** was checked:
  - The package-table row in `scripts/python-service.sh` and the gate 13 legs 13k–13m in `docs/development.md` are both in the diff.
  - The missing `layers` entry and conventions document are covered by the review's "Checked and weighed" rationale. That rationale also covers the lessons-ledger tree-guard registration rule.
  - `plugin/` is not in the diff, as the review states.
- **No unactionable gate.** Finding 1 does not wait on a later phase.
- **Parity.** Off, so nothing to spot-check.

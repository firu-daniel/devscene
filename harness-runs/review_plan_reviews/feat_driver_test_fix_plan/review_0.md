# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 2's helper rule stops at the blank line after the bullets, so the 4-line count it requires fails against the unchanged core** — refers to review finding #2. Offending file: `harness-runs/code_reviews/feat_driver_test_fix_plan_code_review/finding_2.md`, `**Fix:**` step 1.
   Step 1 defines the new helper as returning *"every non-blank line after the line starting with `_ROUTES_LEAD`, up to the first blank line after a non-blank line, or the next line starting with `#`"*. It then says *"That is the two `- ` bullets plus the two sentence lines"* and requires exactly 4 lines. The two statements contradict each other. In `plugin/instructions/plan_orchestration_instructions_core.md` → **The `fixable: 0` park's routes.**, the lead paragraph is followed by a blank line, the two bullets, **another blank line**, and then the two sentences (`Stopping the run is not an answer: …` / `Going on to Phase D with the gate failing is not a route: …`). Under the stated rule the collection ends at the blank line after the second bullet, so the helper returns only the two bullets.
   Probe: `bash scripts/scratch-run.sh harness-runs/scratch/rprr_finding2_helper.py plugin/instructions/plan_orchestration_instructions_core.md` implements the rule as worded. It printed `2`, followed by only the two `- ` bullet lines. An implementer who follows step 1 as written gets a check 8 that reports `yields 2 line(s), not 4` against the real core. That makes `tests/test_run_gates_agreement.py` fail, and the two sentences the finding exists to hold are still never compared.
   **Class:** Wrong build
   **Failure:** If the implementer writes the helper as `finding_2.md` step 1 defines it, then it returns the two bullets alone, and `tests/test_run_gates_agreement.py`'s real-core check 8 case fails with `yields 2 line(s), not 4`.
   **Fix:** In `finding_2.md`, rewrite step 1's boundary rule so that it actually yields the bullets and the sentences. For example: every non-blank line after the `_ROUTES_LEAD` line, skipping blank lines, up to the next line starting with `#`. That collects exactly the two bullets and the two sentences before `### G.2.1 Architecture gate over the test fix plan`. Or describe it as two blocks: the `- ` bullet block, then the next non-blank block. Keep the exactly-4 count and the "That is the two `- ` bullets plus the two sentence lines" sentence consistent with whichever rule you state. Edit only `finding_2.md`. The index, its pointer and its readiness entry stay unchanged.

## Should Fix
_None._

## Nice to Have
_None._

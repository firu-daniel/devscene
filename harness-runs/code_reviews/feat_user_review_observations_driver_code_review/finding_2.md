### 2. The README's phase-table paragraph does not say how the round's observations row is resolved

**File:** `devscene-flow-host/README.md` (**The phase table.**) — "UI-test plan and round Run gates rows by `host/engine_run.py` → `_function_row_resolved`" and "the UI-test plan row by the same check over `RU`."

Task 16 edited this paragraph to add `REVIEW_OBSERVATIONS_PHASE` to the `user_review` engine's row list. The paragraph's account of how each row is resolved was not extended. It lists the rows `_function_row_resolved` resolves, and then the entry each one is checked over, and it stops at "the UI-test plan row by the same check over `RU`". The new row is resolved the same way: `host/engine_run.py` → `_resolved` calls `_function_row_resolved(…, REVIEW_OBSERVATIONS_ENTRY, call_is_open=True)`, which `host/engine_run.py`'s own docstring states ("round statistics and round observations rows by `_function_row_resolved` … `R5s` or `R5o`"). The round statistics row, which an earlier branch added, is missing from the same two lists. The fix names both, so the list matches `_resolved`.

A reader of the README cannot tell from this paragraph what makes the round's observations row resolved, or that a saved `Call` leaves it unresolved.

**Fix:** in **The phase table.** paragraph of `devscene-flow-host/README.md`:

1. Replace

   > and the Run gates, docs-survey, statistics, observations, clarification-digest, run-complete, fix-planning, UI-test plan and round Run gates rows by `host/engine_run.py` → `_function_row_resolved`.

   with

   > and the Run gates, docs-survey, statistics, observations, clarification-digest, run-complete, fix-planning, UI-test plan, round Run gates, round statistics and round observations rows by `host/engine_run.py` → `_function_row_resolved`.

2. Replace

   > and the UI-test plan row by the same check over `RU`.

   with

   > the UI-test plan row by the same check over `RU`, the round statistics row by the same check over `R5s`, and the round observations row by the same check over `R5o`.

This is a prose edit. No test reads this file, so the fix runs no test.

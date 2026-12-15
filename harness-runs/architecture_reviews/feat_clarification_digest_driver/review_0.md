# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix
1. **`task_9_plan.md` — hold the three absent-answer literals to their plugin owner with a committed test, not a one-time search.** The new `host/clarification_digest.py` will state three literals owned by `plugin/instructions/clarification_digest_instructions.md` → `## The entry format`. The only agreement check the plan gives is the verification line "search each one in both with `git grep -F`", which nothing repeats after the task lands. `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` calls a literal only one side knows about a silent contract break, and this layer already holds such copies with a committed source guard (`devscene-flow-host/tests/test_review_literals.py`). No conventions document requires that test for a new literal, so this does not gate.
   **Fix:** add a case to `devscene-flow-host/tests/test_clarification_digest.py` that reads the instruction file as read-only input and asserts each literal occurs in its `## The entry format` section.

2. **`task_3_plan.md` — the numbered `<source>` departs from the marker rule's owner, which the plan leaves unchanged.** `plugin/instructions/untrusted_input.md` → `## The markers` defines `<source>` as the repo-relative path the text came from, and says text containing `=== END UNTRUSTED DATA` is never inlined. Task 9 has the driver inline it under `<path> (2)`, and discloses this in its Assumption. The task prompt supports the choice: it asks for every question and the whole answer, still marked as untrusted. But Task 3 documents the numbered form only in the digest module, and the scope register marks `untrusted_input.md` `no-change`. The rule's single owner then contradicts a module that cites it (`.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`).
   **Fix:** add one clause to `## The markers` naming the run driver's digest as the exception and pointing to the digest module's new section, and change that file's disposition in the scope register.

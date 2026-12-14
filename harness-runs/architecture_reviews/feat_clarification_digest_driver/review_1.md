# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_9_plan.md` — hold the three absent-answer literals to their plugin owner with a committed test, not a one-time search.** `plugin/instructions/clarification_digest_instructions.md` → `## The entry format` owns the three `no answer file on disk — …` literals, and the new `host/clarification_digest.py` copies them. The only agreement check is the verification line "search each one in both with `git grep -F`", which nothing repeats after the task lands. `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` calls a literal only one side knows about a silent contract break, and this layer already guards such copies in `devscene-flow-host/tests/test_review_literals.py`. No conventions document requires the test for a new literal, so this does not gate.
   **Fix:** add a case to `devscene-flow-host/tests/test_clarification_digest.py` that reads the instruction file as read-only input and asserts each literal occurs in its `## The entry format` section.

2. **`task_3_plan.md` — the numbered `<source>` departs from the marker rule's owner, which the plan leaves unchanged.** `plugin/instructions/untrusted_input.md` → `## The markers` defines `<source>` as the repo-relative path the text came from, and says text containing `=== END UNTRUSTED DATA` is never inlined. Task 9 has the driver inline such text under `<path> (2)`. Its Assumption discloses this, and the task prompt supports it: every question and the whole answer must be in the digest, still marked as untrusted. Task 3 documents the numbered form only in the digest module, while the scope register marks `untrusted_input.md` `no-change`, so the rule's single owner contradicts a module that cites it (`.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`).
   **Fix:** add one clause to `## The markers` naming the run driver's digest as the exception and pointing to the digest module's new section, and change that file's disposition in the scope register.

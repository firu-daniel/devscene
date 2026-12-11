# Architecture review — round 1

verdict: PASS
review_mode: full

## Nice to Have

1. **`task_1_plan.md` — the test header cites `docs/sandbox-verification.md` §5 F18 one commit before Task 2 writes that row.** The **The file header.** bullet has the *Not covered* paragraph say that "`docs/sandbox-verification.md` §5 F18 records the measurement". Task 1 ships first in the ordered list, so for one commit the comment names a row that does not exist yet. The branch as a whole resolves it, and the citation is a code comment (`plugin/instructions/finding_grades.md` → `## Never a Must Fix on its own`), so this is ordering only.
2. **Story index `## Scope register` — the rows still cite line numbers.** Carried over from round 0: every row also carries a resolving anchor, and the register labels the numbers as plan-time hints. That makes them a stale-hint-beside-anchor in a point-in-time artifact (`plugin/instructions/finding_grades.md` → `## Nice to Have`).

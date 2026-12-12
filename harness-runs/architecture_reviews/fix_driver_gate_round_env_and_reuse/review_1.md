# Architecture review — round 1

verdict: PASS
review_mode: full

## Nice to Have
1. **"Resolved path" does not say which form** — `task_3_plan.md`, the Work bullet on G.1's round-cap escalation, "The escalation gives that file's resolved path."
   The wrapper prints `<log>` repo-relative, and G.2 asks for repo-relative paths in what it escalates. Saying "repo-relative path" here would keep a machine path out of the question file, in line with `.claude/context/conventions.md` → `## The testing bar`, the self-containment gate bullet. Read from the plan and the core, not executed.
2. **A link to `/dev/null` also reads as a sandbox placeholder** — `task_1_plan.md`, the bullet "A sandbox placeholder is not a dirty tree."
   Carried from round 0: `[ -c <path> ]` follows symbolic links, so an untracked link to `/dev/null` outside the state directory is skipped although it can be committed. The header's residuals could name it. Read, not executed.

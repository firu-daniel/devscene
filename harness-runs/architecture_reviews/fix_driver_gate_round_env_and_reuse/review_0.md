# Architecture review — round 0

verdict: PASS
review_mode: full

## Nice to Have
1. **A link to `/dev/null` also reads as a sandbox placeholder** — `task_1_plan.md`, the bullet "A sandbox placeholder is not a dirty tree."
   `[ -c <path> ]` follows symbolic links, so an untracked link to `/dev/null` outside the state directory is skipped like the `bwrap` device, although it can be committed. The planned test relies on this, because `plantPlaceholder` uses such a link as its stand-in. The header's residuals (the **Header** bullet) could name it beside the three already listed. Read from the plan and `cli/test/helpers/runner-git-shim.mjs`, not executed.

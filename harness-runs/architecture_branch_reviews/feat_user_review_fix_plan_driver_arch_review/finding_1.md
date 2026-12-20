### 1. List the fix-implementation fork as a citer of the core's dispatch blocks

**Site:** `docs/instruction-files.md` → `## 1. Who cites each shared module` → `### plugin/instructions/user_review_fix_plan_writing_instructions_core.md`, the list opening "This list is for the heading `## Dispatch blocks` and the three under it".

**Class:** Broken contract
**Failure:** If a maintainer renames or moves `## Dispatch blocks` in the core and updates every document this list names, then `plugin/instructions/user_review_fixes_instructions_autonomous.md` still points at the old heading, and its reference to the two findings folders does not resolve.

**Problem.** This branch moves the fix-plan loop's dispatch prompts under a new heading, `## Dispatch blocks`, and adds a citer list for it. The same branch repoints `plugin/instructions/user_review_fixes_instructions_autonomous.md`, in the bullet **(a) Fix-plan convergence gates**, from the core's `## Flow` steps 7 and 8 to that heading:

> the two gate findings folders that `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_core.md` → `## Dispatch blocks` names in the `findings_folder:` lines

The new list names the two copies of the graph and two test files, and leaves this plugin file out. A search for the heading outside the core finds only the two graph copies, `docs/instruction-files.md` and this fork, so it is the one missing plugin citer.

**Rule.** `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`: "`docs/instruction-files.md` → `## 1. Who cites each shared module` lists the documents that point at it; a new citer joins that list in the same change." The list's own section repeats it: "A new citer joins the module's list in the same change."

**Fix.** In `docs/instruction-files.md`, add one entry to that list, first, ahead of the graph entry:

```markdown
- `plugin/instructions/user_review_fixes_instructions_autonomous.md` — the bullet **(a) Fix-plan convergence gates**, which reads the two gates' findings folders from the `findings_folder:` lines of their blocks
```

Change nothing else in the list, and nothing in the plugin file: its pointer is correct.

**Verification:** search `plugin/` for `## Dispatch blocks` and confirm that every file found, other than the core itself, is in the list.

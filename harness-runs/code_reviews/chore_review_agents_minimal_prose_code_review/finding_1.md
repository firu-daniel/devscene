### 1. The allowlist sentence that Tasks 5 and 6 planned to cut is still in `review-plan-reviewer.md` and `docs-reviewer.md`

**File:** `plugin/agents/review-plan-reviewer.md` (opening paragraph): "and that omission is deliberate: it makes the read-only guarantee a tool-level one rather than a prose request." Also `plugin/agents/docs-reviewer.md` (opening paragraph), same sentence.

Before this branch, eight of the ten reviewers carried the sentence `` Your `tools:` allowlist carries no `Edit`, and that omission is deliberate: it makes the read-only guarantee a tool-level one rather than a prose request. `` (some also had the tail `Do not treat it as an oversight to work around.`). The plan cut it from all eight: Task 2 from `architecture-reviewer.md` and `business-parity-reviewer.md`, Task 3 from `branch-reviewer.md` and `skeptic-reviewer.md`, Task 4 from `task-plan-reviewer.md` and `ui-tests-plan-reviewer.md`, Task 5 from `review-plan-reviewer.md` and Task 6 from `docs-reviewer.md`. Tasks 3 and 4 made their cuts on the stated condition that *"Tasks 2, 4, 5 and 6 cut every copy, so removing it here leaves no copy behind on the branch"* (`task_3_plan.md` → **Deviations from plan:**; `task_4_plan.md` → **Deviations from plan:**).

Tasks 5 and 6 each skipped the cut because of the other file's copy. Task 5 kept it because *"`plugin/agents/docs-reviewer.md` carries its own copy of it"*, and Task 6 kept it because *"`plugin/agents/review-plan-reviewer.md` carries it word for word"*. Both of those files are in the branch's own list of ten, and the per-cut check stops a cut only for a copy **outside** the file in scope. The story index states the same limit: *"No other sentence a file outside the ten carries is cut or reworded"*. Because the two tasks deferred to each other, the sentence is now gone from six reviewers and still in two. Every remaining clause in it is rationale: the sentence before it already says what the reviewer writes, so the reviewer reads it and does nothing differently.

This is prose that predates the branch and that no file quotes (`git grep -n -F -e 'omission is deliberate' -- plugin cli` finds only these two files plus `conventions-reviewer.md`, whose own sentence is worded differently and is the one `.claude/context/plugin.md` → `## Frontmatter` quotes). So no Must Fix failure sentence applies. Its only defect is that a cut the plan assigned was not made.

**Fix:** delete the same sentence from both files, and change nothing else in either paragraph.

In `plugin/agents/review-plan-reviewer.md`, the opening paragraph becomes:

```markdown
**You report findings. You do not edit the review file.** The only file you write is your own findings file, a probe file excepted (`${CLAUDE_PLUGIN_ROOT}/instructions/probe_route.md` → `## A reviewer's probe`).
```

In `plugin/agents/docs-reviewer.md`, the opening paragraph becomes:

```markdown
**You do not edit the document.** The only file you write is your own findings file.
```

Leave `plugin/agents/conventions-reviewer.md` alone: its sentence is a different one, `.claude/context/plugin.md` quotes it, and it is outside this branch's scope. Then confirm that `git grep -n -F -e 'omission is deliberate' -- plugin/agents` lists only `conventions-reviewer.md`. This fix edits no test file, so it runs no test.

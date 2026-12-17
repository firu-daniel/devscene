### 2. Task 5 kept the "key off it" clause in `review-plan-reviewer.md` because of a sentence that only shares its words

**File:** `plugin/agents/review-plan-reviewer.md` (`**Index (\`review_path\`):**` readiness bullet): "The heading text MUST match that exact string — the orchestrator and the commit step key off it."

Task 5 → **Work:** listed this cut: *"In the **Index (`review_path`):** readiness bullet, cut ` — the orchestrator and the commit step key off it`."* The implementer did not make it, and gave this reason under **Deviations from plan:**: *"`plugin/samples/sample_task_plan.md` carries its own copy (`(the orchestrator and the commit step key off it)`)."* The per-cut rule in every task file says *"A hit that only shares the words with an unrelated sentence does not"* stop a cut. The sample's text is a parenthetical inside its own sentence about the story index, and it neither quotes nor cites the reviewer's sentence. Task 3 → **Deviations from plan:** had already classed this exact phrase that way (*"independent sentences that only share wording"*). Tasks 2 and 3 cut the same clause from `architecture-reviewer.md`, `business-parity-reviewer.md`, `branch-reviewer.md` and `skeptic-reviewer.md` on that same reasoning. So `review-plan-reviewer.md` is now the only reviewer that still carries it.

The clause is rationale. The rule the reviewer acts on is in the words before the dash, and the reviewer grades nothing differently because of it. That makes this a planned cut that was not made, not a behaviour defect.

**Fix:** in `plugin/agents/review-plan-reviewer.md`, in the readiness bullet under **Index (`review_path`):**, change

```markdown
The heading text MUST match that exact string — the orchestrator and the commit step key off it.
```

to

```markdown
The heading text MUST match that exact string.
```

Change nothing else in that bullet, and leave `plugin/samples/sample_task_plan.md` untouched. This fix edits no test file, so it runs no test.

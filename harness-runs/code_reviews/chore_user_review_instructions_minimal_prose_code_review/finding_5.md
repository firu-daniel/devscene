### 5. Drop Phase QA from the `<commit_call>` row's `Used at` cell

**File:** `plugin/instructions/user_review_fixes_instructions_core.md` → `## Mode contract — bindings this file uses`, the `<commit_call>` row — "`## Phase QA`; `unit_loop_core.md`; `## Phase E — QA testing`"

The rewritten `Used at` cell lists this file's own `## Phase QA` as a place that uses `<commit_call>`. No step there does. Task 10 wrote the cell while the phase still mentioned the call, and Task 11 then cut the bullet holding that mention. The commits made during QA belong to the orchestration core's `## Phase E — QA testing`, which the cell already lists. The augment's commit belongs to the autonomous fork's `## Override L`, which states its own call.

No step fails because of this, so it is a Should Fix.

**Fix:** in that row, replace the `Used at` cell

```markdown
`## Phase QA`; `unit_loop_core.md`; `## Phase E — QA testing`; `## Phase G — Run gates`
```

with

```markdown
`unit_loop_core.md`; `## Phase E — QA testing`; `## Phase G — Run gates`
```

- [ ] Leave the `<escalate>` and `<ask>` rows unchanged: QA.0 does use both.

**Verification:** `grep -n '<commit_call>' plugin/instructions/user_review_fixes_instructions_core.md` prints the table row alone, and that row no longer names `## Phase QA`.

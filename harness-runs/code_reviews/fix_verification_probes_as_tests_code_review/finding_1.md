### 1. The architecture reviewer's scope-boundary sentence cites the probe route by bare filename

**File:** `plugin/agents/architecture-reviewer.md` (`## Scope boundary (avoid overlap with the sibling reviewers)`) — "a plan's write-then-delete verification step (`probe_route.md` → `## The route`)"

This branch adds a clause to the scope-boundary sentence that lists what the architecture reviewer may grade Must Fix. The clause cites the probe route as a bare `probe_route.md`. `.claude/context/conventions.md` → `## Plugin asset authoring` requires every reference from one plugin asset to another to be written `${CLAUDE_PLUGIN_ROOT}/<path>`. The same sentence already uses that form for `${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md`, and the new check bullet added earlier in the same file cites `${CLAUDE_PLUGIN_ROOT}/instructions/probe_route.md` → `## The route` correctly. A bare filename does not resolve from an adopter's repository root.

The grade is Should Fix and not Must Fix. The agent reaches the same section through the fully rooted citation in its own `**No write-then-delete verification.**` bullet, so no step it follows fails as a result.

**Fix:** in that sentence, replace

```
a plan's write-then-delete verification step (`probe_route.md` → `## The route`)
```

with

```
a plan's write-then-delete verification step (`${CLAUDE_PLUGIN_ROOT}/instructions/probe_route.md` → `## The route`)
```

Change nothing else in the sentence. Its first words, `**Only architecture violations,`, are the substring `cli/test/must-fix-triggers-corpus.test.mjs` → `NOT_A_GRADE` matches, so they must stay as they are. Neither `cli/test/must-fix-triggers-corpus.test.mjs` nor `cli/test/probe-becomes-test-corpus.test.mjs` reads this citation's spelling. This fix creates and edits no test file, so it runs no test file of its own. The tree guards whose `covers` glob reaches `plugin/agents/architecture-reviewer.md` run under `unit_loop_core.md` → `## The test-run rule` point 7.

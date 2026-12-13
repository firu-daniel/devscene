### 3. The user-review autonomous fork quotes a Done-summary line this branch renamed

**File:** `plugin/instructions/user_review_fixes_instructions_autonomous.md` (the paragraph opening "**D.2 Done summary.** This fork emits the module's Done-summary bullet") — "the same discipline as that core's own zero-file `Nice to Have observations:` omission"

This branch renamed the line in `plugin/instructions/user_review_fixes_instructions_core.md` → `### D.2 Done summary`. The core now prints the paths under a `Should Fix and Nice to Have observations:` line, and omits the bullet when its `grep -lE` command lists none. The fork still quotes the old name, `Nice to Have observations:`.

"Zero-file" is out of date as well. Every review now saves a file, so the bullet is omitted when no file carries such an observation, not when there are no files.

`.claude/context/plugin.md` states the rule this breaks: "Never paraphrase a wire literal or a cited anchor … renaming one is an edit to every file that quotes it."

**Proof:** a search for `Nice to Have observations` across `plugin/`, `docs/`, `cli/`, `devscene-flow-host/` and `.claude/` finds the core's renamed bullet and this one quote of the old name. The code review did not raise it.

This is a Should Fix: the fork cites the line only as a comparison, so no step fails.

**Fix:** in that paragraph, replace

```
the same discipline as that core's own zero-file `Nice to Have observations:` omission.
```

with

```
the same discipline as that core's own omission of its `Should Fix and Nice to Have observations:` bullet when no file carries one.
```

The edit is prose and needs no test run.

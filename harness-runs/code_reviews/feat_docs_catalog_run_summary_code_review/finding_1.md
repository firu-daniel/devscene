### 1. Drop the sentence in `## Resume` that changes nothing the session does

**File:** `plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Resume (every re-entry — fresh, or pause-resume)` — "It adds the section when the branch has none; `unchanged:` means the section was there already."
**Class:** Broken contract
**Failure:** If the docs orchestrator loads `docs_orchestration_instructions_autonomous.md`, then it reads "It adds the section when the branch has none; `unchanged:` means the section was there already.", which changes nothing it does.

The branch adds this paragraph to `## Resume`:

> With no `[ ]` entry left, go to `## The run's section of the run summary`. It adds the section when the branch has none; `unchanged:` means the section was there already.

The first sentence is the instruction. The second describes what the script does and what one of its outputs means. The session acts the same way without it: it goes to the section either way, and step 2 there already says that exit `0` prints `written: <path>` or `unchanged: <path>` and to "go to step 3 in both cases".

Rule: `.claude/context/plugin.md` → `## Writing agent prose`: an instruction file carries only what its reader must do, the facts it needs to do that, and every edge case, and each rule is stated once.

**Fix:** delete the second sentence, so the paragraph reads exactly:

```markdown
With no `[ ]` entry left, go to `## The run's section of the run summary`.
```

No instruction replaces the deleted sentence. No other file quotes it. Change nothing else in the file.

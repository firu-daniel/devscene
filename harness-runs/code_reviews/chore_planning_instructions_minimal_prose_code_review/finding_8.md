### 8. A walker test comment quotes a sentence this branch deleted

**File:** `cli/test/flow-walker-ui-and-reentry.test.mjs` (test `(2) with phases.qa false the UI loop never runs and P2 is never flipped`) — "at creation by `phases.qa` being `false` is"

The file's header says every expected action is "a literal written here, citing its sentence by heading and quoted substring". The comment in test (2) cites Override 5 of `plugin/instructions/task_plan_writing_instructions_autonomous.md` with the quote "**already resolved and is never flipped**". This branch replaced that sentence with "Never flip a `P2` seeded `[-]` at creation (canonical-doc §1.5).", so the quote no longer resolves. The assertion itself is still right, and the test passes.

**Fix:** replace the end of the comment:

```js
  // through to `## Convergence`, which reports the loop as not run". Override 5: a `P2` seeded `[-]`
  // at creation by `phases.qa` being `false` is "**already resolved and is never flipped**".
```

with:

```js
  // through to `## Convergence`, which reports the loop as not run". Override 5: "Never flip a `P2`
  // seeded `[-]` at creation", which is how `phases.qa` being `false` seeds it.
```

Change no assertion. This is the only test file the fix edits, so it is the only one to run.

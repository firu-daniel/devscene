### 3. A walker test comment quotes a ledger sentence this branch reworded

**File:** `cli/test/flow-walker-ui-and-reentry.test.mjs` — "// and "does **not** advance any `>= 5` iteration cap"."

The comment quotes `plugin/instructions/autonomous_pause_and_ledger.md` §2.5 word for word. This branch reworded that sentence to "advances **no** `>= 5` iteration cap", so the quotation no longer exists in the file it cites. The task prompt's `## Decided` says the branch that cuts a phrase updates the comment that quotes it. Task 16 did so for the §1.6 comment in `cli/test/flow-walker-resume.test.mjs` and missed this one. The assertions are unaffected.

**Fix:** replace the two comment lines

```js
  // `autonomous_pause_and_ledger.md` §2.5: a dispatch that died on an API overload is re-dispatched,
  // and "does **not** advance any `>= 5` iteration cap".
```

with

```js
  // `autonomous_pause_and_ledger.md` §2.5 → **Trigger.**: a dispatch that died on an API overload is
  // re-dispatched and advances no iteration cap.
```
